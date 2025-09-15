from typing import Dict
from uuid import uuid4
from datetime import datetime

from docmintservice.domain.business import Business
from docmintservice.model.business_record import BusinessRecord
from docmintservice.model.business_user_record import BusinessUserRecord

def map_dict_to_business_record(data: Dict[str, str]) -> BusinessRecord:
    return BusinessRecord(
        business_id=data.get("business_id"),
        name=data.get("name"),
        email=data.get("email"),
        phone=data.get("phone"),
        industry_type=data.get("industry_type"),
        address=data.get("address"),
        profile_pic_url=data.get("profile_pic_url"),
    )

def map_business_to_business_record(business: Business) -> BusinessRecord:
    business_record = BusinessRecord(
        business_id=business.business_id,
        name=business.name,
        email=business.email,
        phone=business.phone,
        industry_type=business.industry_type,
        address=business.address,
        profile_pic_url=business.profile_pic_url,
    )
    return business_record

def map_business_record_to_business(record: BusinessRecord) -> Business:
    return Business(
        business_id=str(record.business_id),
        name=str(record.name),
        email=str(record.email),
        phone=str(record.phone),
        industry_type=str(record.industry_type),
        address=str(record.address),
        profile_pic_url=str(record.profile_pic_url) if record.profile_pic_url is not None else None,
        created_at=record.created_at if record.created_at else None,
        updated_at=record.updated_at if record.updated_at else None,
    )

def to_record(data: Dict[str, str]) -> BusinessRecord:
    return map_dict_to_business_record(data)

def to_response(record: BusinessRecord) -> Business:
    return map_business_record_to_business(record)

class BusinessMapper:
    pass

business_mapper = BusinessMapper()