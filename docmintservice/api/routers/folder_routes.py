from fastapi import APIRouter, Depends, HTTPException
from typing import List, Annotated
from uuid import UUID
import logging

from docmintservice.repo.datasource import DataSource
from docmintservice.repo.folder_repo import FolderRepo
from docmintservice.domain.folder_req_res import Folder, CreateFolderRequest, UpdateFolderRequest
from docmintservice.api.routers.auth_routes import get_authorization_token
from docmintservice.service.auth_service import AuthService
from pydantic import BaseModel

# Setup
router = APIRouter(prefix="/folders", tags=["Folders"])
db = DataSource()
folder_repo = FolderRepo(db=db)
auth_service = AuthService.get_instance()
logger = logging.getLogger("folder_routes")

# Response model for delete
class DeleteResponse(BaseModel):
    message: str

# Utility: extract user_id from token
def get_user_id_from_token(authorization: str) -> str:
    try:
        auth_res = auth_service.authorize(authorization)
        user = getattr(auth_res.session, "user", None)
        user_id = getattr(user, "user_id", None)
        if not user_id:
            raise HTTPException(status_code=401, detail="Unauthorized")
        return user_id
    except Exception as e:
        logger.exception("Authorization failed:")
        raise HTTPException(status_code=500, detail="Authorization error")

# Create folder
@router.post("/create", response_model=Folder)
def create_folder(
    req: CreateFolderRequest,
    authorization: str = Depends(get_authorization_token)
):
    try:
        user_id = get_user_id_from_token(authorization)
        folder = folder_repo.create_folder(name=req.name, user_id=user_id, parent_id=req.parent_id)
        return folder
    except Exception as e:
        logger.exception("Failed to create folder:")
        raise HTTPException(status_code=500, detail="Internal Server Error")

# List folders
@router.get("/list", response_model=List[Folder])
def list_folders(authorization: str = Depends(get_authorization_token)):
    try:
        user_id = get_user_id_from_token(authorization)
        folders = folder_repo.list_folders(user_id=user_id)
        return folders
    except Exception as e:
        logger.exception("Failed to list folders:")
        raise HTTPException(status_code=500, detail="Internal Server Error")

# Update folder
@router.put("/{folder_id}", response_model=Folder)
def update_folder(
    folder_id: UUID,
    req: UpdateFolderRequest,
    authorization: str = Depends(get_authorization_token)
):
    try:
        user_id = get_user_id_from_token(authorization)
        updated_folder = folder_repo.update_folder(folder_id=folder_id, name=req.name, user_id=user_id)
        if not updated_folder:
            raise HTTPException(status_code=404, detail="Folder not found or access denied")
        return updated_folder
    except Exception as e:
        logger.exception("Failed to update folder:")
        raise HTTPException(status_code=500, detail="Internal Server Error")

# Delete folder
@router.delete("/{folder_id}", response_model=DeleteResponse)
def delete_folder(
    folder_id:str,
    authorization: Annotated[str, Depends(get_authorization_token)]
):
    """
    Delete a folder by ID.

    - Checks if the user is authorized
    - Verifies the folder is empty
    - Deletes the folder if permitted
    """
    try:
        user_id = get_user_id_from_token(authorization)

        if folder_repo.folder_has_documents(folder_id):
            raise HTTPException(
                status_code=409,
                detail="Folder is not empty. Please delete or move all documents first."
            )

        success = folder_repo.delete_folder(folder_id=folder_id, user_id=user_id)
        if not success:
            raise HTTPException(status_code=404, detail="Folder not found or access denied")

        return {"message": "Folder deleted successfully"}
    except Exception as e:
        logger.exception("Failed to delete folder:")
        raise HTTPException(status_code=500, detail="Internal Server Error")
