from datetime import datetime

from sqlalchemy import UUID


class FileCreate(FileBase):
    pass

class FileResponse(FileBase):
    file_id: UUID
    created_at: datetime
    updated_at: Optional[datetime]

from typing import Optional, List
from docmintservice.domain import PublicRequest
from docmintservice.domain.file import File
from docmintservice.domain.document_meta import Document  # Use Pydantic Document


class FileUploadRequest(PublicRequest):
    file: bytes  # Expecting raw file data (can be changed to UploadFile if needed)
    file_name: str
    user_id: str
    folder_id: Optional[str] = None
    file_type: Optional[str] = None
    file_size: Optional[int] = None


class FileUploadResponse(PublicRequest):
    file_id: str
    file_url: str
    message: str = "Upload successful"


class GetFileListRequest(PublicRequest):
    user_id: str
    business_id: Optional[str] = None


class GetFileListResponse(PublicRequest):
    documents: List[Document]  # Now uses Pydantic Document

