"""
-- Created by Bikash Saud
-- Treeleaf Technologies Pvt. Ltd.
-- Created on 2023-08-29
"""

from minio import Minio

from docmintservice.utils.exception import InvalidError
from docmintservice.utils.singleton import Singleton
from docmintservice.utils.loggerutil import TreeLogger
from docmintservice.settings import Settings


class MinioStorageClient(metaclass=Singleton):
    def __init__(self):
        try:
            self.minio_host = Settings.MINIO_HOST
            self._client = Minio(
                self.minio_host,
                access_key=Settings.BUCKET_ACCESS_KEY,
                secret_key=Settings.BUCKET_SECRET_KEY,
                secure=Settings.BUCKET_MODE_SECURE
            )
        except Exception as e:
            raise InvalidError(f"Error while creating the client: {e}")


class MinioFileManager:
    def __init__(self, minio_storage_client, bucket_name=None):
        self.logger = TreeLogger(__name__)
        self.storage_client = minio_storage_client
        self.bucket_name = bucket_name
        self.minio_host = minio_storage_client.minio_host
    

    

    def upload(self, source_filename, destination_filepath, bucket_name=None):
        """Uploads a file to the bucket and make it public."""
        try:
            import urllib.parse  # To encode the URL
            self.logger.info(f"Start uploading file to bucket.{self.storage_client.get_client()}")
            _bucket_name = bucket_name if bucket_name is not None else self.bucket_name
            bucket = self.storage_client.get_client().bucket_exists(_bucket_name)
            if not bucket:
                self.storage_client.get_client().make_bucket(_bucket_name)
            else:
                self.logger.info(f"Bucket '{_bucket_name}' already exists.")
            self.storage_client.get_client().fput_object(bucket_name, destination_filepath, source_filename)
            object_url = f"{Settings.BUCKET_PROTOCOL}://{self.minio_host}/{_bucket_name}/{destination_filepath}"

            return object_url
        except Exception as e:
            self.logger.error("Error uploading file to bucket: {}".format(e))
            return None


MINIO_FILE_MANAGER = None
_DEFAULT_BUCKET = Settings.BUCKET_NAME
_DEFAULT_BUCKET_HOST = Settings.MINIO_HOST


def get_minio_file_manager() -> MinioFileManager:
    global MINIO_FILE_MANAGER
    if MINIO_FILE_MANAGER is None:
        MINIO_FILE_MANAGER = MinioFileManager(MinioStorageClient(), bucket_name=_DEFAULT_BUCKET)
    return MINIO_FILE_MANAGER
