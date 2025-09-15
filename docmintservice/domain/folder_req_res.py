from pydantic import BaseModel
from typing import Optional

class CreateFolderRequest(BaseModel):
    name: str
    parent_id: Optional[str] = None

class UpdateFolderRequest(BaseModel):
    name: str

class Folder(BaseModel):  # ✅ This is missing in your code, should define response model
    folder_id: str
    name: str
    parent_id: Optional[str]
    user_id: str
    created_at: Optional[str]
    updated_at: Optional[str]
