from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from sqlmodel import Session, select, col
from app.models.schemas import (
    GenerateRequest, GenerateResponse, InvitationMeta, SSEMessage
)
from app.models.sql_models import User, Invitation
from app.services.storage_service import storage_service
from app.config import settings
from app.graph.workflow import invitation_workflow
from app.api.deps import get_current_user
from app.core.db import engine
import asyncio
import json
import shutil
from uuid import uuid4
from pathlib import Path
from typing import Dict, List
from datetime import datetime

router = APIRouter()

# Global task queues for SSE
task_queues: Dict[str, asyncio.Queue] = {}

STYLE_TEMPLATES = [
    {
        "id": "chinese-classic",
        "name": "中式古典",
        "description": "红色金色为主，牡丹纹样，端庄大气",
        "prompt": "中式古典婚礼风格，以中国红和金色为主色调，融入牡丹、祥云等传统纹样，端庄大气，喜庆祥和",
        "preview_color": "#C9363E"
    },
    {
        "id": "romantic-garden",
        "name": "浪漫花园",
        "description": "粉色花卉，清新浪漫，花瓣飘落",
        "prompt": "浪漫花园婚礼风格，柔和粉色和淡绿色，充满鲜花和自然元素，清新浪漫，如置身花园之中",
        "preview_color": "#E8B4B8"
    },
    {
        "id": "minimalist-modern",
        "name": "极简现代",
        "description": "黑白灰金，简约高级，几何线条",
        "prompt": "极简现代风格，黑白灰为基调搭配金色点缀，简约大气的几何线条，高级感与现代感并存",
        "preview_color": "#2C2C2C"
    },
    {
        "id": "vintage-film",
        "name": "复古胶片",
        "description": "暖色调，胶片质感，怀旧温馨",
        "prompt": "复古胶片风格，暖色调滤镜质感，带有微妙的颗粒感和褪色效果，怀旧而温馨",
        "preview_color": "#C4956A"
    },
    {
        "id": "starry-night",
        "name": "星空之夜",
        "description": "深蓝星空，闪烁星光，梦幻浪漫",
        "prompt": "星空之夜主题，深蓝色和紫色的夜空背景，点缀闪烁的星星和月光，梦幻浪漫",
        "preview_color": "#1B1464"
    }
]

def handle_rotation(user_id: int):
    """
    Enforce 'Recent 5' rule:
    Keep max 5 non-favorite invitations. Delete oldest if limit exceeded.
    """
    with Session(engine) as session:
        # Select all non-favorite invitations for user, ordered by time desc
        statement = select(Invitation).where(
            Invitation.user_id == user_id,
            Invitation.is_favorite == False
        ).order_by(Invitation.created_at.desc())
        
        invitations = session.exec(statement).all()
        
        if len(invitations) > 5:
            # Identify victims (from 6th onwards)
            to_delete = invitations[5:]
            for inv in to_delete:
                # 1. Delete from DB
                session.delete(inv)
                
                # 2. Delete from Disk
                inv_path = Path(settings.INVITATION_DIR) / inv.id
                if inv_path.exists():
                    shutil.rmtree(inv_path, ignore_errors=True)
            
            session.commit()

async def process_workflow(task_id: str, request: GenerateRequest, user_id: int):
    """
    Background task to run LangGraph workflow and push updates to SSE queue.
    """
    queue = task_queues.get(task_id)
    if not queue:
        return

    try:
        # Initial State
        user_photos = [storage_service.get_upload_path(pid) for pid in request.photo_ids]
        user_photos = [p for p in user_photos if p] # Filter valid paths
        
        music_path = ""
        if request.music_id:
             m_path = storage_service.get_upload_path(request.music_id)
             if m_path:
                 music_path = m_path

        initial_state = {
            "invitation_id": task_id,  # Force assemble to use this ID
            "user_photos": user_photos,
            "user_prompt": request.style_prompt,
            "invitation_info": request.invitation_info.model_dump(),
            "music_path": music_path,
            "enable_childhood_photo": request.enable_childhood_photo,
            "status": "started",
            "progress": 0,
            "retry_count": 0
        }
        
        final_invitation_url = None
        invitation_id = task_id
        
        # Stream updates from LangGraph
        async for event in invitation_workflow.astream(initial_state):
             for node, updates in event.items():
                 if updates.get("invitation_url"):
                     final_invitation_url = updates["invitation_url"]

                 # Human-friendly messages
                 node_messages = {
                     "analyze_photos": "📸 正在分析照片...",
                     "generate_childhood_photo": "👶 正在生成童年合照...",
                     "expand_prompt": "💡 正在扩展设计需求...",
                     "generate_page": "🎨 正在生成页面代码...",
                     "assemble_files": "📦 正在组装文件...",
                 }
                 
                 msg = SSEMessage(
                     status=updates.get("status", "processing"),
                     progress=updates.get("progress", 0),
                     message=node_messages.get(node, f"Step {node} completed"),
                     invitation_url=None 
                 )
                 await queue.put(msg.model_dump())
        
        final_invitation_url = f"{settings.BASE_URL}/i/{invitation_id}/index.html"
        
        # Save to DB
        with Session(engine) as session:
            new_invitation = Invitation(
                id=invitation_id,
                user_id=user_id,
                is_favorite=False,
                created_at=datetime.utcnow()
            )
            session.add(new_invitation)
            session.commit()
            
        # Trigger Rotation (sync)
        handle_rotation(user_id)

        # Send completion message
        await queue.put({
            "status": "done", 
            "progress": 100, 
            "message": "Generation completed!",
            "invitation_url": final_invitation_url
        })

    except Exception as e:
        print(f"Workflow Error: {e}")
        await queue.put({
            "status": "error",
            "progress": 0,
            "message": f"Error: {str(e)}"
        })
    finally:
        pass


@router.post("/generate", response_model=GenerateResponse)
async def generate_invitation(
    request: GenerateRequest,
    current_user: User = Depends(get_current_user)
):
    """Start generation task (Authenticated)."""
    task_id = str(uuid4())
    task_queues[task_id] = asyncio.Queue()
    
    # Start background task
    asyncio.create_task(process_workflow(task_id, request, current_user.id))
    
    return GenerateResponse(task_id=task_id, status="started")


@router.get("/status/{task_id}")
async def stream_status(task_id: str):
    """SSE endpoint for task status (Public for now, task_id is secret enough)."""
    queue = task_queues.get(task_id)
    if not queue:
        raise HTTPException(status_code=404, detail="Task not found")

    async def event_generator():
        try:
            while True:
                try:
                    data = await asyncio.wait_for(queue.get(), timeout=600)
                except asyncio.TimeoutError:
                    yield f"data: {json.dumps({'status': 'error', 'progress': 0, 'message': 'Generation timed out'}, ensure_ascii=False)}\n\n"
                    break

                yield f"data: {json.dumps(data, ensure_ascii=False)}\n\n"
                
                if data.get("status") in ["done", "error"]:
                    break
        except asyncio.CancelledError:
            pass
        finally:
            await asyncio.sleep(5)
            if task_id in task_queues:
                del task_queues[task_id]

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.get("/invitation/{invitation_id}")
async def get_invitation_meta(
    invitation_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get metadata for a generated invitation (Authenticated)."""
    # 1. Check DB
    with Session(engine) as session:
        inv = session.get(Invitation, invitation_id)
        if not inv:
             raise HTTPException(status_code=404, detail="Invitation not found")
        if inv.user_id != current_user.id:
             raise HTTPException(status_code=403, detail="Not authorized")
        
        return {
            "invitation_id": inv.id,
            "invitation_url": f"{settings.BASE_URL}/i/{inv.id}/index.html",
            "created_at": inv.created_at.isoformat(),
            "groom_name": "Groom", # TODO: Store this in DB too? For now, dummy.
            "bride_name": "Bride",
            "is_favorite": inv.is_favorite
        }

@router.get("/invitations")
async def list_invitations(current_user: User = Depends(get_current_user)):
    """List user's history."""
    with Session(engine) as session:
        statement = select(Invitation).where(Invitation.user_id == current_user.id).order_by(Invitation.created_at.desc())
        invitations = session.exec(statement).all()
        
        return [
            {
                "id": inv.id,
                "url": f"{settings.BASE_URL}/i/{inv.id}/index.html",
                "created_at": inv.created_at,
                "is_favorite": inv.is_favorite
            }
            for inv in invitations
        ]

@router.post("/invitation/{invitation_id}/favorite")
async def toggle_favorite(
    invitation_id: str,
    current_user: User = Depends(get_current_user)
):
    """Toggle favorite status (Max 10 favorites)."""
    with Session(engine) as session:
        inv = session.get(Invitation, invitation_id)
        if not inv:
            raise HTTPException(status_code=404, detail="Invitation not found")
        if inv.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized")
        
        # If currently NOT favorite, check limit before adding
        if not inv.is_favorite:
            count = session.query(Invitation).filter(
                Invitation.user_id == current_user.id,
                Invitation.is_favorite == True
            ).count()
            if count >= 10:
                raise HTTPException(status_code=400, detail="Max 10 favorites allowed")
            inv.is_favorite = True
        else:
            inv.is_favorite = False
            
        session.add(inv)
        session.commit()
        session.refresh(inv)
        return {"id": inv.id, "is_favorite": inv.is_favorite}

@router.get("/templates")
async def get_templates():
    return STYLE_TEMPLATES
