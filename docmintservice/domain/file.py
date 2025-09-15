from datetime import datetime
from typing import Optional
from pydantic import BaseModel

class File(BaseModel):
    file_id: str  # Use str instead of UUID
    name: str
    folder_id: Optional[str] = None  # Keep as str
    user_id: str
    file_url: str
    file_size: Optional[int] = None
    file_type: Optional[str] = None
    created_at: datetime = datetime.utcnow()  # Use the current UTC time
    updated_at: datetime = datetime.utcnow()  # Use the current UTC time

    class Config:
        from_attributes = True  # for ORM mapping
