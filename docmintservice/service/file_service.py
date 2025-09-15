from typing import Optional, List
from minio import Minio
from minio.error import S3Error
import urllib3

from docmintservice.domain.file import File
from docmintservice.repo.file_repo import FileRepo
from docmintservice.settings import Settings

class FileService:
    def __init__(self, repo: FileRepo, minio_host: str, access_key: str, secret_key: str, bucket_name: str):
        self.repo = repo

        # Suppress warnings for self-signed certificates
        urllib3.disable_warnings()

        # Sanitize minio_host to ensure it points to the correct API endpoint
        sanitized_host = minio_host.split('//')[-1].split('/')[0] if '//' in minio_host else minio_host

        # Initialize Minio client
        self.minio_client = Minio(
            sanitized_host,
            access_key=access_key,
            secret_key=secret_key,
            secure=minio_host.startswith("https"),
            http_client=urllib3.PoolManager(cert_reqs='CERT_NONE')
        )
        self.bucket_name = bucket_name

        # Ensure the bucket exists
        try:
            if not self.minio_client.bucket_exists(bucket_name):
                self.minio_client.make_bucket(bucket_name)
        except S3Error as e:
            raise Exception(f"Failed to connect to MinIO: {str(e)}")

    def upload_file(self, file: File, file_path: str) -> File:
        try:
            object_name = f"files/{file.name}"
            self.minio_client.fput_object(self.bucket_name, object_name, file_path)

            settings = Settings()
            file.file_url = f"{settings.BUCKET_PROTOCOL}://{settings.MINIO_HOST}/{self.bucket_name}/{object_name}"

            return self.repo.create_file(file)
        except S3Error as e:
            raise Exception(f"Failed to upload file to MinIO: {str(e)}")

    def get_file(self, file_id: str) -> Optional[File]:
        return self.repo.get_file_by_id(file_id)

    def list_files(self, user_id: str, folder_id: Optional[str] = None) -> List[File]:
        return self.repo.list_files(user_id, folder_id)
