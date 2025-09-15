import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, ForeignKey, DateTime, JSON
)
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import relationship, declarative_base
from pydantic import  ConfigDict

Base = declarative_base()

class Folder(Base):
    __tablename__ = "folder"

    folder_id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    folder_name = Column(String(255), nullable=False)
    # add other folder columns as needed

    documents = relationship("Document", back_populates="folder")


class Document(Base):
    __tablename__ = "documents"
    model_config = ConfigDict(from_attributes=True)

    document_id = Column(String(255), primary_key=True)
    document_name = Column(String(255), nullable=True)
    folder_id = Column(PG_UUID(as_uuid=True), ForeignKey("folder.folder_id"), nullable=True)
    user_id = Column(String(255), ForeignKey("user.user_id"), nullable=False)
    document_url = Column(String(255), nullable=False)
    business_id = Column(String(255), nullable=True)
    meta_data = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    folder = relationship("Folder", back_populates="documents")
