from typing import List
from docmintservice.repo.document_repo import DocumentRepo
from docmintservice.repo.search_repo import SearchRepo
from docmintservice.model.document_record import Document as DocumentRecord
from docmintservice.model.folder_record import FolderRecord
from docmintservice.domain.search_req_res import (
    SearchRequest,
    SearchResponse,
    FileSearchResult,
    FolderSearchResult,
    TextSearchResult,
)
from sqlalchemy.orm import Session


class SearchService:
    def __init__(self, document_repo: DocumentRepo, db: Session):
        self.document_repo = document_repo
        self.search_repo = SearchRepo(db)

    def search(self, req: SearchRequest):
        files = self.document_repo.search_files_by_folder_author_keywords(req.query, limit=req.limit)
        folders = self.document_repo.search_folders(req.query, limit=req.limit)
        metadata_results = []
        if req.meta_field:
            metadata_results = self.document_repo.search_metadata_field(req.meta_field, req.query, req.limit, req.user_id)
        return SearchResponse(
            files=files,
            folders=folders,
            metadata_results=metadata_results
        )
