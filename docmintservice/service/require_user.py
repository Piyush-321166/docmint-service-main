# auth_service.py (bottom or near AuthService class, but outside it)

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")  # or your login route

async def require_user(token: str = Depends(oauth2_scheme)):
    auth_service = AuthService.get_instance()
    auth_response = auth_service.authorize(token)
    if auth_response.error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=auth_response.msg or "Unauthorized",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return auth_response.session.user
