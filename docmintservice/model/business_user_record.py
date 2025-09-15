import uuid

from sqlalchemy import Column, DateTime, String, func, false
from docmintservice.repo.datasource import Base

class BusinessUserRecord(Base):
    __tablename__ = "business_user"

    business_user_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String,nullable=False)
    business_id = Column(String, nullable=False)
    role = Column(String, nullable=True,default="admin")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
