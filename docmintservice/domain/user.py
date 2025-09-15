from typing import Optional

from pydantic import BaseModel


class User(BaseModel):
    user_id: Optional[str] = None
    email: str
    username: Optional[str] = None
    full_name: str
    phone: Optional[str] = None
    profile_pic_url: Optional[str] = None
    role: Optional[str] = "user"
