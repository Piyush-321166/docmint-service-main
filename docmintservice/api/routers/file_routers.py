from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from typing import List
from docmintservice.repo.datasource import DataSource
from docmintservice.repo.file_repo import FileRepo
from docmintservice.service.file_service import FileService
from docmintservice.domain.file import File as FileDomain
from docmintservice.domain.file_req_res import (
    FileUploadRequest,
    FileUploadResponse,
    GetFileListRequest,
    GetFileListResponse,
)
from docmintservice.api.routers.auth_routes import get_authorization_token
from docmintservice.service.auth_service import AuthService
import tempfile

router = APIRouter(prefix="/files", tags=["Files"])
db = DataSource()
file_repo = FileRepo(db=db)
file_service = FileService(file_repo)
auth_service = AuthService.get_instance()


@router.post("/upload", response_model=FileUploadResponse)
def upload_file(
    user_id: str,
    business_id: str = None,
    meta_data: dict = None,
    upload_file: UploadFile = File(...),
    authorization: str = Depends(get_authorization_token),
):
    try:
        auth_res = auth_service.authorize(authorization)
        user = getattr(auth_res.session, "user", None)
        token_user_id = getattr(user, "user_id", None)
        if not token_user_id or token_user_id != user_id:
            raise HTTPException(status_code=401, detail="Unauthorized")

        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(upload_file.file.read())
            tmp_path = tmp.name

        document = FileDomain(
            document_id="",
            document_name=upload_file.filename,
            folder_id=None,
            document_url="",
            user_id=user_id,
            business_id=business_id,
            meta_data=meta_data,
        )

        saved_document = file_service.upload_file(document=document, file_path=tmp_path)

        return FileUploadResponse(
            document_id=saved_document.document_id,
            document_url=saved_document.document_url,
            message="Upload successful"
        )

    except Exception as e:
        print("Error in upload_file:", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/list", response_model=GetFileListResponse)
def list_files(
    req: GetFileListRequest,
    authorization: str = Depends(get_authorization_token),
):
    try:
        auth_res = auth_service.authorize(authorization)
        user = getattr(auth_res.session, "user", None)
        token_user_id = getattr(user, "user_id", None)
        if not token_user_id or token_user_id != req.user_id:
            raise HTTPException(status_code=401, detail="Unauthorized")

        files = file_service.list_files(user_id=req.user_id, business_id=req.business_id)
        return GetFileListResponse(documents=files)

    except Exception as e:
        print("Error in list_files:", e)
        raise HTTPException(status_code=500, detail=str(e))
