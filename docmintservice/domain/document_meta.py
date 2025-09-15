from __future__ import annotations
from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, Extra



class PublishedMeta(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None

class EditMeta(BaseModel):
    edited_at: Optional[datetime] = None
    edited_by: Optional[str] = None  # Changed to string to store user_id directly
    description: Optional[str] = None  # Optional: reason or description of edit

class DocumentMetaData(BaseModel, extra=Extra.allow):
    authors: Optional[List[str]] = None
    supervisor: Optional[List[str]] = None
    date: Optional[datetime] = None
    published_by: Optional[PublishedMeta] = None
    keywords: Optional[List[str]] = None
    
    # Note: edit_history, is_deleted, deleted_at, deleted_by moved to documents table

class Document(BaseModel):
    document_id: str
    document_name: Optional[str] = None
    folder_id: Optional[UUID] = None
    document_url: str
    user_id: str
    business_id: Optional[str] = None
    meta_data: Optional[DocumentMetaData] = None
    
    # Fields moved from document_metadata
    edit_history: Optional[List[EditMeta]] = None
    is_deleted: bool = False
    deleted_at: Optional[datetime] = None
    deleted_by: Optional[str] = None
    
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {
        "from_attributes": True
    }

    def to_dict(self):
        """Convert Pydantic object to dict with JSON-safe values."""
        data = self.model_dump()
        if self.meta_data:
            data["meta_data"] = self.meta_data.model_dump()  # <-- serialize to dict
        return data

    @classmethod
    def from_orm(cls, obj):
        """Custom from_orm method to handle field mapping."""
        data = {}
        for field in cls.model_fields:
            if hasattr(obj, field):
                value = getattr(obj, field)
                if field == 'meta_data' and value:
                    # Handle backward compatibility: map 'author' to 'authors'
                    if isinstance(value, dict):
                        if 'author' in value and 'authors' not in value:
                            value['authors'] = value.pop('author')
                        value = DocumentMetaData(**value)
                elif field in ['edit_history', 'deleted_by', 'deleted_at', 'is_deleted']:
                    # Handle new fields moved from metadata
                    value = getattr(obj, field, None)
                    if field == 'is_deleted' and value is None:
                        value = False
                data[field] = value
        return cls(**data)
