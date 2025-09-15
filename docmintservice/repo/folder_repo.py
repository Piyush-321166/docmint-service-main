from typing import List, Optional
from docmintservice.model.folder_record import FolderRecord
from docmintservice.domain.folder_req_res import Folder  # Import corrected model
from docmintservice.repo.datasource import DataSource, Repo
from docmintservice.utils import uuidutil
from docmintservice.model.document_record import Document as DocumentRecord

def _map_folder_record_to_folder(record: FolderRecord) -> Folder:
    return Folder(
        folder_id=str(record.folder_id),
        name=record.name,
        parent_id=record.parent_id,
        user_id=record.user_id,
        created_at=record.created_at.isoformat() if record.created_at else None,
        updated_at=record.updated_at.isoformat() if record.updated_at else None,
    )

class FolderRepo(Repo):
    def __init__(self, db: DataSource):
        super().__init__(db)

    def create_folder(self, name: str, user_id: str, parent_id: Optional[str] = None) -> Folder:
        with self.db.get_session() as session:
            folder_record = FolderRecord(
                folder_id=uuidutil.get_uuid(),
                name=name,
                parent_id=parent_id,
                user_id=user_id,
            )
            session.add(folder_record)
            session.commit()
            session.refresh(folder_record)
            return _map_folder_record_to_folder(folder_record)

    def list_folders(self, user_id: str) -> List[Folder]:
        with self.db.get_session() as session:
            records = session.query(FolderRecord).filter(FolderRecord.user_id == user_id).all()
            return [_map_folder_record_to_folder(r) for r in records]

    def update_folder(self, folder_id: str, name: str, user_id: str) -> Optional[Folder]:
        with self.db.get_session() as session:
            folder_record = session.query(FolderRecord).filter(
                FolderRecord.folder_id == folder_id,
                FolderRecord.user_id == user_id
            ).first()

            if not folder_record:
                return None

            folder_record.name = name
            session.commit()
            session.refresh(folder_record)
            return _map_folder_record_to_folder(folder_record)

    def delete_folder(self, folder_id: str, user_id: str) -> bool:
        with self.db.get_session() as session:
            folder_record = session.query(FolderRecord).filter(
                FolderRecord.folder_id == folder_id,
                FolderRecord.user_id == user_id
            ).first()

            if not folder_record:
                return False

            session.delete(folder_record)
            session.commit()
            return True

    def folder_has_documents(self, folder_id):
        with self.db.get_session() as sess:
            count = sess.query(DocumentRecord).filter(DocumentRecord.folder_id == folder_id).count()
            return count > 0
