import os
import shutil
import uuid
import aiofiles
import asyncio
from fastapi import UploadFile
from pathlib import Path
from app.config import settings

class StorageService:
    def __init__(self):
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.invitation_base_dir = Path(settings.INVITATION_DIR)
        
    async def save_upload(self, file: UploadFile) -> tuple[str, str]:
        """
        Save uploaded file to uploads/ directory.
        Returns: (file_id, file_path)
        """
        file_ext = Path(file.filename).suffix
        file_id = str(uuid.uuid4())
        file_name = f"{file_id}{file_ext}"
        file_path = self.upload_dir / file_name

        # Read content
        content = await file.read()
        
        # Write asynchronously
        async with aiofiles.open(file_path, 'wb') as out_file:
            await out_file.write(content)

        return file_id, str(file_path)

    async def create_invitation_dir(self, invitation_id: str) -> str:
        """
        Create structured directory:
        invitations/{id}/
          photos/
          music/
        """
        inv_dir = self.invitation_base_dir / invitation_id
        (inv_dir / "photos").mkdir(parents=True, exist_ok=True)
        (inv_dir / "music").mkdir(parents=True, exist_ok=True)
        return str(inv_dir)

    async def copy_photos_to_invitation(self, photo_paths: list[str], invitation_dir: str) -> list[str]:
        """
        Copy photos from uploads to invitation dir with simple names.
        Returns relative paths for HTML use: ["./photos/photo1.jpg", ...]
        """
        inv_photos_dir = Path(invitation_dir) / "photos"
        relative_paths = []
        
        for idx, src_path in enumerate(photo_paths):
            src = Path(src_path)
            if src.exists():
                # Rename to simple name: photo1.jpg
                new_name = f"photo{idx+1}{src.suffix}"
                dst = inv_photos_dir / new_name
                # Async copy to avoid blocking
                await asyncio.to_thread(shutil.copy2, src, dst)
                relative_paths.append(f"./photos/{new_name}")
            else:
                print(f"Warning: Photo not found at {src_path}")
        
        return relative_paths

    async def copy_music_to_invitation(self, music_path: str, invitation_dir: str) -> str:
        """
        Copy music file to invitation dir.
        Returns relative path: "./music/bgm.mp3"
        """
        inv_music_dir = Path(invitation_dir) / "music"
        src = Path(music_path)
        
        if src.exists():
            new_name = f"bgm{src.suffix}"
            dst = inv_music_dir / new_name
            await asyncio.to_thread(shutil.copy2, src, dst)
            return f"./music/{new_name}"
        return ""

    async def write_invitation_files(self, invitation_dir: str, html: str, css: str, js: str):
        """
        Write dynamic files: index.html, style.css, script.js
        """
        base = Path(invitation_dir)
        
        async with aiofiles.open(base / "index.html", "w", encoding="utf-8") as f:
            await f.write(html)
            
        async with aiofiles.open(base / "style.css", "w", encoding="utf-8") as f:
            await f.write(css)
            
        async with aiofiles.open(base / "script.js", "w", encoding="utf-8") as f:
            await f.write(js)

    def get_upload_path(self, file_id: str) -> str:
        """Use glob to find file with ID regardless of extension"""
        for f in self.upload_dir.glob(f"{file_id}.*"):
            return str(f)
        return ""

    def get_invitation_url(self, invitation_id: str) -> str:
        return f"{settings.BASE_URL}/i/{invitation_id}"

# Global singleton
storage_service = StorageService()
