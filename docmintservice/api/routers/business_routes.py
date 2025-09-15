from fastapi import APIRouter, Depends, HTTPException, Query
from docmintservice.repo.user_repo import UserRepo
from docmintservice.repo.business_repo import BusinessRepo
from docmintservice.repo.datasource import DataSource
from docmintservice.service.auth_service import AuthService
from docmintservice.service.business_service import BusinessService
from docmintservice.utils import loggerutil
from docmintservice.service.user_service import UserService
from docmintservice.api.routers.auth_routes import get_authorization_token
from docmintservice.domain.business_req_res import (
    CreateBusinessRequest, CreateBusinessResponse,
    GetBusinessRequest, GetBusinessResponse,
    ListBusinessRequest, ListBusinessResponse
)
from sqlalchemy.exc import IntegrityError

router = APIRouter(prefix="/business", tags=["Businesses"])

db = DataSource()
user_repo = UserRepo(db=db)
business_repo = BusinessRepo(db=db)
auth_service = AuthService.get_instance()
user_service = UserService(
    auth_service=auth_service,
    user_repo=user_repo,
    minio_client=None,
    business_repo=business_repo  # Added missing argument
)
business_service = BusinessService(
    auth_service=auth_service,
    business_repo=business_repo,
    user_repo=user_repo,
    user_service=user_service
)
logger = loggerutil.get_logger(__name__)

@router.post("/signup", response_model=CreateBusinessResponse)
def signup_business(req: CreateBusinessRequest):
    """
    Create a new business without requiring authorization.
    """
    try:
        response = business_service.create_business(req)
        return response
    except Exception as e:
        logger.exception(e)
        return CreateBusinessResponse(error=True, msg=str(e))

@router.get("/list_businesses", response_model=ListBusinessResponse)
def list_businesses(
        skip: int = Query(0, description="Number of businesses to skip"),
        limit: int = Query(10, description="Maximum number of businesses to return"),
        authorization: str = Depends(get_authorization_token)
):
    try:
        auth_response = auth_service.authorize(authorization)
        if auth_response.error:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        req = ListBusinessRequest(authorization=authorization, skip=skip, limit=limit)
        return business_service.list_businesses(req)
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(e)
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/{business_id}", response_model=GetBusinessResponse)
def get_business_by_id(business_id: str, authorization: str = Depends(get_authorization_token)):
    try:
        auth_response = auth_service.authorize(authorization)
        if auth_response.error:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        req = GetBusinessRequest(business_id=business_id, authorization=authorization)
        return business_service.get_business_by_id(req)
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(e)
        raise HTTPException(status_code=500, detail=str(e))