from typing import Optional, List

from docmintservice.domain import BaseRequest, BaseResponse
from docmintservice.domain.business import Business
from docmintservice.domain.common import PublicRequest
from docmintservice.domain.user import User


class CreateBusinessRequest(PublicRequest):
    name: str
    email: str
    phone: str
    industry_type: str
    address: str
    profile_pic_url: str
    password: str


class CreateBusinessResponse(BaseResponse):
    business: Optional[Business] = None


class UpdateBusinessRequest(BaseRequest):
    # business_id: str
    business: Business


class UpdateBusinessResponse(BaseResponse):
    business: Optional[Business] = None


class ListBusinessRequest(BaseRequest):
    skip: Optional[int] = 0
    limit: Optional[int] = 10


class ListBusinessResponse(BaseResponse):
    businesses: Optional[List[Business]] = None


class GetBusinessRequest(BaseRequest):
    business_id: str


class GetBusinessResponse(BaseResponse):
    business: Optional[Business] = None

