# from typing import Optional, List, Dict, Any
# from uuid import UUID
# from pydantic import BaseModel
# from docmintservice.domain import PublicRequest
#
#
# class DocumentUploadRequest(PublicRequest):
#     file: bytes
#     file_name: str
#     user_id: str
#     business_id: Optional[str] = None
#     meta_data: Optional[dict] = None
#
#
# class DocumentUploadResponse(PublicRequest):
#     document_id: str
#     document_url: str
#     message: str = "Upload successful"
#
#
# class GetFileListRequest(PublicRequest):
#     user_id: str
#     business_id: Optional[str] = None
#
#
# class DocumentResponse(BaseModel):  # NEW response model
#     document_id: str
#     document_name: Optional[str]
#     folder_id: UUID
#     document_url: str
#     name: str
#     business_id: Optional[str]
#     meta_data: Optional[Dict[str, Any]]
#
#
# class GetFileListResponse(PublicRequest):
#     documents: List[DocumentResponse]  # Use the new Pydantic model
from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel
from docmintservice.domain import PublicRequest
from docmintservice.domain.document_meta import DocumentMetaData, PublishedMeta
from pydantic import BaseModel

class DeleteDocumentRequest(BaseModel):
    document_id: str


class DocumentUploadRequest(PublicRequest):
    file: bytes
    file_name: str
    user_id: str
    business_id: Optional[str] = None
    meta_data: Optional[dict] = None


class DocumentUploadResponse(BaseModel):
    document_id: str
    document_url: str
    message: str
    meta_data: DocumentMetaData  # <-- This is required!


class GetFileListRequest(PublicRequest):
    user_id: str
    business_id: Optional[str] = None


class DocumentResponse(BaseModel):  # NEW response model
    document_id: str
    document_name: Optional[str]
    folder_id: UUID
    document_url: str
    name: str
    business_id: Optional[str]
    meta_data: Optional[Dict[str, Any]]


class GetFileListResponse(PublicRequest):
    documents: List[DocumentResponse]  # Use the new Pydantic model


# --- New model for edit metadata entry ---
class EditMeta(BaseModel):
    edited_at: Optional[datetime] = None
    edited_by: Optional[PublishedMeta] = None
    description: Optional[str] = None  # Reason or description for edit


# --- Request model to update metadata ---
class MetaDataUpdateRequest(BaseModel):
    document_id: UUID
    updated_by: PublishedMeta  # Who updated the document metadata
    update_description: Optional[str] = None  # Optional description for the update
    meta_data: Optional[dict] = None  # Metadata updates to apply


# --- Request model for soft delete ---
class SoftDeleteRequest(BaseModel):
    document_id: UUID
    deleted_by: PublishedMeta  # Who deleted the document
    reason: Optional[str] = None  # Optional reason for deletion


# class DeleteDocumentRequest:
#     pass

class DocumentMetaDataUpdateRequest(BaseModel):
    document_id: str
    updated_by: PublishedMeta
    update_description: Optional[str] = None
    meta_data: Dict[str, Any]

