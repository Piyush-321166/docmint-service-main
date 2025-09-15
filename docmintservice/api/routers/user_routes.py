from fastapi import APIRouter, Depends, Query, HTTPException
from docmintservice.api.routers.auth_routes import get_authorization_token
from docmintservice.api.routers.business_routes import business_repo
from docmintservice.domain import ErrorCode
from docmintservice.domain.user_req_res import (
    CreateUserResponse, CreateUserRequest,
    ListUserRequest, ListUserResponse,
    GetUserResponse, GetUserRequest,
    UpdateUserRequest, UpdateUserResponse,
    UpdateUserPasswordRequest, UpdateUserPasswordResponse
)
from docmintservice.minio_client import MinioClient
from docmintservice.repo.datasource import DataSource
from docmintservice.repo.user_repo import UserRepo
from docmintservice.service.auth_service import AuthService
from docmintservice.service.user_service import UserService
from docmintservice.utils import loggerutil

router = APIRouter(prefix="/user", tags=["Users"])

db = DataSource()
user_repo = UserRepo(db=db)
auth_service = AuthService(user_repo=user_repo)
minio_client = MinioClient()
user_service = UserService(auth_service=auth_service, user_repo=user_repo, minio_client=minio_client,business_repo=business_repo)  # Pass minio_client

logger = loggerutil.get_logger(__name__)


@router.post("/signup", response_model=CreateUserResponse)
def signup_user(req: CreateUserRequest):
    try:
        response = user_service.create_user(req)
        return response
    except ValueError as e:
        logger.error(e)
        return CreateUserResponse(error=True, msg=str(e), code=ErrorCode.BAD_REQUEST)
    except Exception as e:
        logger.exception(e)
        return CreateUserResponse(error=True, msg=str(e), code=ErrorCode.INTERNAL_ERROR)


@router.get("/users", response_model=ListUserResponse)
def get_all_users(
        authorization: str = Depends(get_authorization_token),
        skip: int = Query(0, description="Number of users to skip"),
        limit: int = Query(10, description="Maximum number of users to return")
):
    try:
        req = ListUserRequest(skip=skip, limit=limit)
        res = user_service.list_users(req, authorization)
        return res
    except Exception as e:
        logger.exception(f"Authentication error: {e}")
        return ListUserResponse(error=True, msg=str(e), code=ErrorCode.INTERNAL_ERROR)


@router.get("/{user_id}", response_model=GetUserResponse)
def get_user(user_id: str, authorization: str = Depends(get_authorization_token)):
    try:
        req = GetUserRequest(user_id=user_id, authorization=authorization)
        return user_service.get_user_by_id(req)
    except Exception as e:
        logger.exception(f"Error: {e}")
        return GetUserResponse(error=True, msg=str(e), code=ErrorCode.INTERNAL_ERROR)

@router.put("/update/{user_id}", response_model=UpdateUserResponse)
def update_user(
    user_id: str,
    req: UpdateUserRequest,
    authorization: str = Depends(get_authorization_token)
):
    try:
        req.user_id = user_id
        res = user_service.update_user(req, authorization)
        return res
    except Exception as e:
        logger.exception(f"Error: {e}")
        return UpdateUserResponse(error=True, msg=str(e))

@router.post("/update_password", response_model=UpdateUserPasswordResponse)
def update_password(
    req: UpdateUserPasswordRequest,
    authorization: str = Depends(get_authorization_token)
):
    response = user_service.update_user_password(req, authorization)
    if not response.success:
        raise HTTPException(status_code=400, detail=response.msg)
    return response