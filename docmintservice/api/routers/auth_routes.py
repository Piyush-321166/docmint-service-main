from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from docmintservice.domain import ErrorCode
from docmintservice.domain.auth import LoginResponse, Session, LogoutResponse
from docmintservice.service.auth_service import AuthService
from docmintservice.utils import loggerutil

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")

logger = loggerutil.get_logger(__name__)

router = APIRouter(tags=["Auth"])
auth_service = AuthService.get_instance()


async def get_authorization_token(authorization: str = Depends(oauth2_scheme)):
    print("Authorization: ", authorization)
    return authorization


async def authorize(authorization: str = Depends(oauth2_scheme)):
    res = auth_service.authorize(authorization)
    if res.error:
        raise HTTPException(status_code=res.code.value, detail=res.msg)
    return res.session.user


@router.post("/login", response_model=LoginResponse)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    try:
        res = auth_service.login(form_data.username, form_data.password)
        return res
    except ValueError as ve:
        logger.error(f"Validation error: {ve}")
        return LoginResponse(error=True, code=ErrorCode.UNAUTHORIZED, msg=str(ve))
    except Exception as e:
        logger.exception(f"Authentication error: {e}")
        return LoginResponse(error=True, code=ErrorCode.INTERNAL_ERROR, msg=str(e))


import traceback

@router.post("/token", response_model=Session)
async def token(form_data: OAuth2PasswordRequestForm = Depends()):
    try:
        res = auth_service.login(form_data.username, form_data.password)
        if res.error:
            logger.error(f"Invalid credentials for user: {form_data.username}")
            raise HTTPException(status_code=res.code.value, detail=res.msg)
        return res.session
    except ValueError as ve:
        logger.error(f"Validation error: {ve}")
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        logger.error(f"Authentication exception: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal Server Error")



@router.post("/logout", response_model=LogoutResponse)
async def logout(token: str = Depends(oauth2_scheme)):
    try:
        return auth_service.logout(token)
    except ValueError as ve:
        logger.error(f"Validation error: {ve}")
        return LogoutResponse(error=True, code=ErrorCode.UNAUTHORIZED, msg=str(ve))
    except Exception as e:
        logger.exception(f"Authentication error: {e}")
        return LogoutResponse(error=True, code=ErrorCode.INTERNAL_ERROR, msg=str(e))




oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")

def require_user(token: str = Depends(oauth2_scheme)) -> Session:
    auth_service = AuthService.get_instance()
    auth_response = auth_service.authorize(token)
    if auth_response.error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=auth_response.msg or "Could not validate credentials"
        )
    return auth_response.session