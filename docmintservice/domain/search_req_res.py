from pydantic import BaseModel
from typing import List, Optional, Literal, Any
from uuid import UUID

class SearchRequest(BaseModel):
    query: str
    limit: int = 10
    user_id: Optional[str] = None
    meta_field: Optional[str] = None

class FileSearchResult(BaseModel):
    id: UUID
    name: str
    folder_id: Optional[UUID]

class FolderSearchResult(BaseModel):
    id: UUID
    name: str
    parent_id: Optional[UUID]

class TextSearchResult(BaseModel):
    id: UUID
    content_snippet: str
    file_id: Optional[UUID]

class SearchResponse(BaseModel):
    files: List[Any] = []
    folders: List[Any] = []
    metadata_results: List[Any] = []
