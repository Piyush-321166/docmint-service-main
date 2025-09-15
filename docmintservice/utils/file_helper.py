import os
import tempfile

from docmintservice.utils.file_manager import get_minio_file_manager
from docmintservice.utils.loggerutil import TreeLogger
from docmintservice.settings import Settings

logger = TreeLogger(__name__)
def allowed_file(filename):
    return '.' in filename and f"{filename.rsplit('.', 1)[1].lower()}" in Settings.DOCUMENT_ALLOWED_EXTENSIONS


async def image_upload_handler(id, file, content_type):
    status, file_path, filename = await save_file_to_temp(id, file, content_type)
    if status:
        try:
            logger.info(f"upload file to minio: file path: {file_path}")
            file_type, ext = content_type.split("/")
            logger.info(f"content type: {file_type, ext}")
            bucket = Settings.BUCKET_NAME
            source_path = file_path
            dest_path = f"uploaded_pdf/{filename}"
            file_url = get_minio_file_manager().upload(source_path, dest_path, bucket)
            logger.info(f"File url: {file_url}")
            return True, file_url, source_path, filename
        except Exception as e:
            logger.exception(f"Exception file upload: {e}")
            return False, "", "", ""
    else:
        return False, "", "", ""


async def save_file_to_temp(pdf_id, file, content_type):
    temp_dir = tempfile.mkdtemp()
    try:
        file_type, ext = content_type.split("/")
        file_ext = ""
        if ext == "pdf":
            file_ext = f".pdf"
        else:
            file_ext = f".jpg"
        
        pdf_name = f"{pdf_id}"
        filename = f"{pdf_name}{file_ext}"
        temp_path = os.path.join(pdf_name, filename)
        temp_file_path = os.path.join(temp_dir, temp_path)
        os.makedirs(os.path.dirname(temp_file_path), exist_ok=True)
        with open(temp_file_path, "wb") as f:
            f.write(file.file.read())
        return True, temp_file_path, temp_path
    except Exception as e:
        logger.exception(f"Exception to save file: {e}")
        return False, "", ""

