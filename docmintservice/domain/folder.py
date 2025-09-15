from datetime import datetime
from typing import Optional
from pydantic import BaseModel

class Folder(BaseModel):
    folder_id: Optional[str] = None  # Use str instead of UUID
    name: str
    parent_id: Optional[str] = None  # Use str instead of UUID
    user_id: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True  # for ORM mapping
