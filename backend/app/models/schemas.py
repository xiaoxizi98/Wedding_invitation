from pydantic import BaseModel
from typing import List, Optional

class UploadResponse(BaseModel):
    photo_ids: List[str]
    photo_urls: List[str]

class InvitationInfo(BaseModel):
    groom_name: str
    bride_name: str
    date: str  # Format: "2026-05-20"
    time: str  # Format: "12:00"
    venue: str
    message: str = "诚邀您参加我们的婚礼"

class GenerateRequest(BaseModel):
    photo_ids: List[str]  # 1~3 items
    style_prompt: str
    invitation_info: InvitationInfo
    music_id: str = "romantic-piano"
    enable_childhood_photo: bool = False

class GenerateResponse(BaseModel):
    task_id: str
    status: str

class SSEMessage(BaseModel):
    status: str  # analyzing | generating | assembling | validating | done | error
    progress: int
    message: str
    invitation_url: Optional[str] = None

class InvitationMeta(BaseModel):
    invitation_id: str
    invitation_url: str
    created_at: str
    groom_name: str
    bride_name: str

class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str

class UserRead(UserBase):
    id: int
    username: str

class Token(BaseModel):
    access_token: str
    token_type: str
