import shutil
from pathlib import Path
from app.graph.state import InvitationState
from app.config import settings
from app.services.storage_service import storage_service


async def assemble_files(state: InvitationState) -> dict:
    """
    Node: Assemble generated HTML/CSS/JS into a directory with photos.
    Creates: invitations/{task_id}/index.html, style.css, script.js, photos/
    """
    print("📦 Node: assemble_files started.")

    task_id = state.get("invitation_id", "")
    if not task_id:
        import uuid
        task_id = uuid.uuid4().hex[:8]

    invitation_dir = Path(settings.INVITATION_DIR) / task_id
    invitation_dir.mkdir(parents=True, exist_ok=True)

    # 1. Write HTML/CSS/JS
    (invitation_dir / "index.html").write_text(state["generated_html"], encoding="utf-8")
    (invitation_dir / "style.css").write_text(state["generated_css"], encoding="utf-8")
    (invitation_dir / "script.js").write_text(state["generated_js"], encoding="utf-8")

    # 2. Copy photos
    photos_dir = invitation_dir / "photos"
    photos_dir.mkdir(exist_ok=True)

    for i, photo_path in enumerate(state["user_photos"]):
        src = Path(photo_path)
        if src.exists():
            ext = src.suffix
            dst = photos_dir / f"photo{i+1}{ext}"
            shutil.copy2(str(src), str(dst))

    # Copy childhood photo
    childhood_path = state.get("childhood_photo_path")
    if childhood_path and Path(childhood_path).exists():
        shutil.copy2(childhood_path, str(photos_dir / "childhood.png"))

    # 3. Copy music (user-uploaded or default)
    music_path = state.get("music_path", "")
    music_src = Path(music_path) if music_path else None
    
    # Fallback to default BGM if user didn't upload music
    if not music_src or not music_src.exists():
        default_bgm = Path("app/assets/music/default_bgm.mp3")
        if default_bgm.exists():
            music_src = default_bgm
        else:
            music_src = None
            print("⚠️ No music file available (no upload & no default_bgm.mp3)")
    
    if music_src and music_src.exists():
        music_dir = invitation_dir / "music"
        music_dir.mkdir(exist_ok=True)
        shutil.copy2(str(music_src), str(music_dir / "bgm.mp3"))

    invitation_url = f"{settings.BASE_URL}/i/{task_id}/index.html"

    print(f"✅ Node: assemble_files completed. Dir: {invitation_dir}")
    return {
        "invitation_id": task_id,
        "invitation_dir": str(invitation_dir),
        "invitation_url": invitation_url,
        "status": "assembling",
        "progress": 80
    }
