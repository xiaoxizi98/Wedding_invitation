from fastapi import APIRouter, UploadFile, File, HTTPException, status
from app.services.storage_service import storage_service
from app.models.schemas import UploadResponse
from app.config import settings
import os
from typing import List

router = APIRouter()

MAX_PHOTO_SIZE = 10 * 1024 * 1024  # 10MB
MAX_MUSIC_SIZE = 15 * 1024 * 1024  # 15MB
ALLOWED_PHOTO_TYPES = ["image/jpeg", "image/png", "image/webp"]
ALLOWED_MUSIC_TYPES = ["audio/mpeg", "audio/wav", "audio/ogg"]

@router.post("/upload", response_model=UploadResponse)
async def upload_photos(photos: List[UploadFile] = File(...)):
    """
    上传照片 (1-3 张).
    """
    if not (1 <= len(photos) <= 20):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="请上传 1 到 20 张照片"
        )

    photo_ids = []
    photo_urls = []

    for photo in photos:
        if photo.content_type not in ALLOWED_PHOTO_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"不支持的文件类型: {photo.filename}. 仅支持 JPEG, PNG, WEBP."
            )
        
        try:
            # 调用 service 保存文件
            file_id, file_path = await storage_service.save_upload(photo)
            
            # 检查文件大小 (保存后检查)
            if os.path.exists(file_path) and os.path.getsize(file_path) > MAX_PHOTO_SIZE:
                os.remove(file_path)
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, 
                    detail=f"文件 {photo.filename} 超过 10MB 限制"
                )

            photo_ids.append(file_id)
            filename = os.path.basename(file_path)
            # 构造访问 URL (需在 main.py 挂载 /uploads)
            photo_urls.append(f"{settings.BASE_URL}/uploads/{filename}")

        except Exception as e:
            # 如果是 HTTPException 直接抛出
            if isinstance(e, HTTPException):
                raise e
            raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")

    return UploadResponse(photo_ids=photo_ids, photo_urls=photo_urls)

@router.post("/upload/music")
async def upload_music(music: UploadFile = File(...)):
    """
    上传背景音乐.
    """
    if music.content_type not in ALLOWED_MUSIC_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的文件类型: {music.filename}. 仅支持 MP3, WAV, OGG."
        )
    
    try:
        file_id, file_path = await storage_service.save_upload(music)
         
        if os.path.exists(file_path) and os.path.getsize(file_path) > MAX_MUSIC_SIZE:
            os.remove(file_path)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail=f"文件 {music.filename} 超过 15MB 限制"
            )
        
        filename = os.path.basename(file_path)
        music_url = f"{settings.BASE_URL}/uploads/{filename}"
        
        return {"music_id": file_id, "music_url": music_url}
        
    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")
