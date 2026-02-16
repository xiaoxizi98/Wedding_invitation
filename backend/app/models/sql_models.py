from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    hashed_password: str

class Invitation(SQLModel, table=True):
    id: str = Field(primary_key=True)  # Using task_id/folder_name as ID
    user_id: int = Field(foreign_key="user.id")
    is_favorite: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Path is redundant if id maps to folder name, but keeping for clarity if needed
    # We can reconstruct path from ID: invitations/{id}
