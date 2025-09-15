import logging
from typing import Optional, List, Dict, Any
from minio import Minio
from minio.error import S3Error
import urllib3
from datetime import datetime, timezone

from docmintservice.domain.document_meta import Document  # Pydantic model
from docmintservice.repo.document_repo import DocumentRepo
from docmintservice.settings import Settings

logger = logging.getLogger("DocumentService")
logger.setLevel(logging.DEBUG)  # Set to INFO or WARNING in production

# Console handler
ch = logging.StreamHandler()
ch.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
ch.setFormatter(formatter)
logger.addHandler(ch)


class DocumentService:
    def __init__(self, repo: DocumentRepo, minio_host: str, access_key: str, secret_key: str, bucket_name: str):
        logger.debug("Initializing DocumentService...")
        self.repo = repo

        urllib3.disable_warnings()

        sanitized_host = minio_host.split('//')[-1].split('/')[0] if '//' in minio_host else minio_host
        logger.debug(f"Sanitized MinIO host: {sanitized_host}")

        self.minio_client = Minio(
            sanitized_host,
            access_key=access_key,
            secret_key=secret_key,
            secure=minio_host.startswith("https"),
            http_client=urllib3.PoolManager(cert_reqs='CERT_NONE')
        )
        self.bucket_name = bucket_name

        # ✅ Safe bucket check
        try:
            if not self.minio_client.bucket_exists(bucket_name):
                logger.info(f"Bucket '{bucket_name}' does not exist. Creating bucket...")
                self.minio_client.make_bucket(bucket_name)
            else:
                logger.info(f"Bucket '{bucket_name}' already exists.")
        except Exception as e:
            logger.error(f"Skipping MinIO connection: {str(e)}")

    def upload_document(self, document: Document, file_path: str) -> Document:
        try:
            object_name = f"documents/{document.document_name}"
            logger.info(f"Uploading file '{file_path}' as object '{object_name}' to bucket '{self.bucket_name}'")

            self.minio_client.fput_object(self.bucket_name, object_name, file_path)

            settings = Settings()
            document.document_url = f"{settings.BUCKET_PROTOCOL}://{settings.MINIO_HOST}/{self.bucket_name}/{object_name}"
            logger.debug(f"Document URL updated to: {document.document_url}")

            now = datetime.now(timezone.utc)
            document.created_at = document.created_at or now
            document.updated_at = now

            # Save document info
            doc = self.repo.create_document(document)
            # Save metadata as a single JSON object
            if hasattr(document.meta_data, 'model_dump'):
                meta_data_dict = document.meta_data.model_dump()
            else:
                meta_data_dict = document.meta_data
            self.repo.create_document_metadata(document.document_id, meta_data_dict)

            return doc

        except S3Error as e:
            logger.error(f"Failed to upload file to MinIO: {str(e)}")
            raise Exception(f"Failed to upload file to MinIO: {str(e)}")

    def get_document(self, document_id: str) -> Optional[Document]:
        logger.debug(f"Fetching document with ID: {document_id}")
        return self.repo.get_document_by_id(document_id)

    def list_documents(self, user_id: str, business_id: Optional[str] = None) -> List[Document]:
        logger.debug(f"Listing documents for user_id={user_id} business_id={business_id}")
        return self.repo.list_documents(user_id, business_id)

    def search_documents_by_name(self, query: str, skip: int = 0, limit: int = 10) -> List[Document]:
        logger.debug(f"Searching documents by name with query='{query}', skip={skip}, limit={limit}")
        return self.repo.search_files(query, skip, limit)

    def search_documents_by_folder(self, query: str, skip: int = 0, limit: int = 10) -> List[Document]:
        logger.debug(f"Searching documents by folder with query='{query}', skip={skip}, limit={limit}")
        return self.repo.search_folders(query, skip, limit)

    def update_metadata(self, document_id: str, updates: Dict[str, Any]) -> Optional[Document]:
        logger.info(f"Updating metadata for document: {document_id}")
        return self.repo.update_document_metadata(document_id, updates)

    # ✍ New: Add to edit history
    def add_edit_history(self, document_id: str, edit_entry: Dict[str, Any]) -> Optional[Document]:
        logger.info(f"Adding edit history to document: {document_id}")
        return self.repo.add_edit_history(document_id, edit_entry)

    # 🗑 New: Soft delete
    def soft_delete_document(self, document_id: str, deleted_by: str) -> Optional[Document]:
        logger.info(f"Soft deleting document: {document_id}")
        return self.repo.soft_delete_document(document_id, deleted_by)
