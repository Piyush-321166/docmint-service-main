# Python
import uuid
from typing import ClassVar, Optional
from sqlalchemy import Column, String, DateTime, Text, ForeignKey
from sqlalchemy.sql import func

from docmintservice.model.business_user_record import BusinessUserRecord
from docmintservice.repo.datasource import Base


class BusinessRecord(Base):
    __tablename__ = "business"

    business_id = Column(String(255), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False)
    phone = Column(String(50), nullable=False)
    industry_type = Column(String(100), nullable=False)
    address = Column(Text, nullable=False)
    profile_pic_url = Column(Text, nullable=True)

    business_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    phone = Column(String, unique=True, nullable=True)
    user_id = Column(String, nullable=False)
    industry_type = Column(String, nullable=True)
    address = Column(String, nullable=True)
    profile_pic_url = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    business_user_record: ClassVar[Optional[BusinessUserRecord]] = None