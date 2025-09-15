from docmintservice.settings import settings
from minio import Minio

class MinioClient:
    def __init__(self):
        self.client = Minio(
            settings.MINIO_HOST.replace("http://", "").replace("https://", ""),
            access_key=settings.BUCKET_ACCESS_KEY,
            secret_key=settings.BUCKET_SECRET_KEY,
            secure=settings.BUCKET_MODE_SECURE
        )
        self.bucket_name = settings.BUCKET_NAME
        self.connected = False

        # Try to check/create bucket safely
        try:
            if not self.client.bucket_exists(self.bucket_name):
                self.client.make_bucket(self.bucket_name)
            self.connected = True
            print(f"Connected to MinIO bucket: {self.bucket_name}")
        except Exception as e:
            print("Skipping MinIO connection:", e)

    def safe_bucket_exists(self):
        """Check if bucket exists safely, without raising exceptions."""
        if not self.connected:
            return False
        try:
            return self.client.bucket_exists(self.bucket_name)
        except Exception:
            return False

    def upload_file(self, file_path, object_name):
        """Upload a file to MinIO safely."""
        if not self.connected:
            print("MinIO not connected. Skipping upload.")
            return None
        try:
            self.client.fput_object(self.bucket_name, object_name, file_path)
            return f"{settings.BUCKET_PROTOCOL}://{settings.MINIO_HOST}/{self.bucket_name}/{object_name}"
        except Exception as e:
            print(f"Failed to upload file to MinIO: {e}")
            return None



