from typing import List, Optional
from docmintservice.model.file_record import FileRecord
from docmintservice.domain.file import File
from docmintservice.repo.datasource import DataSource, Repo
from docmintservice.utils import uuidutil
import logging


def _map_file_record_to_file(record: FileRecord) -> File:
    return File(
        file_id=str(record.file_id),
        name=record.name,
        folder_id=record.folder_id,
        user_id=record.user_id,
        file_url=record.file_url,
        file_size=record.file_size,
        file_type=record.file_type,
        created_at=record.created_at,
        updated_at=record.updated_at,
    )


class FileRepo(Repo):
    def __init__(self, db: DataSource):
        super().__init__(db)

    def create_file(self, name: str, user_id: str, file_url: str, folder_id: Optional[str] = None,
                    file_size: Optional[int] = None, file_type: Optional[str] = None) -> File:
        try:
            with self.db.get_session() as session:
                file_record = FileRecord(
                    file_id=uuidutil.get_uuid(),
                    name=name,
                    folder_id=folder_id,
                    user_id=user_id,
                    file_url=file_url,
                    file_size=file_size,
                    file_type=file_type,
                )
                session.add(file_record)
                session.commit()
                session.refresh(file_record)
                logging.info(f"File created: {file_record.file_id}")
                return _map_file_record_to_file(file_record)
        except Exception as e:
            session.rollback()
            logging.error(f"Error creating file: {e}")
            raise

    def list_files(self, user_id: str, folder_id: Optional[str] = None) -> List[File]:
        try:
            with self.db.get_session() as session:
                query = session.query(FileRecord).filter(FileRecord.user_id == user_id)
                if folder_id:
                    query = query.filter(FileRecord.folder_id == folder_id)
                records = query.all()
                logging.info(f"{len(records)} files found for user {user_id}")
                return [_map_file_record_to_file(r) for r in records]
        except Exception as e:
            logging.error(f"Error listing files: {e}")
            raise

    def delete_file(self, file_id: str, user_id: str) -> bool:
        try:
            with self.db.get_session() as session:
                file_record = session.query(FileRecord).filter(
                    FileRecord.file_id == file_id,
                    FileRecord.user_id == user_id
                ).first()
                if not file_record:
                    logging.warning(f"File not found: {file_id}")
                    return False
                session.delete(file_record)
                session.commit()
                logging.info(f"File deleted: {file_id}")
                return True
        except Exception as e:
            session.rollback()
            logging.error(f"Error deleting file: {e}")
            raise
