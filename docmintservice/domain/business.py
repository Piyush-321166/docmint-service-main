from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class Business(BaseModel):
    business_id: Optional[str] = None
    name: str
    email: str
    phone: str
    industry_type: str
    address: str
    profile_pic_url: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
