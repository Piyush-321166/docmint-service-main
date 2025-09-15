from sqlalchemy.orm import Session
from sqlalchemy import cast, String  # ✅ Required for JSON cast
from typing import List
from docmintservice.model.document_record import Document
from docmintservice.model.folder_record import FolderRecord

class SearchRepo:
    def __init__(self, db: Session):
        self.db = db

    def search_files(self, query: str, skip: int, limit: int) -> List[Document]:
        return (
            self.db.query(Document)
            .filter(Document.document_name.ilike(f"%{query}%"))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def search_folders(self, query: str, skip: int, limit: int) -> List[FolderRecord]:
        # Only use ILIKE on the name (string) field, not folder_id
        return (
            self.db.query(FolderRecord)
            .filter(FolderRecord.name.ilike(f"%{query}%"))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def search_texts(self, query: str, skip: int, limit: int) -> List[Document]:
        return (
            self.db.query(Document)
            .filter(cast(Document.meta_data["content"], String).ilike(f"%{query}%"))
            .offset(skip)
            .limit(limit)
            .all()
        )
