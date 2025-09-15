from sqlalchemy import Column, ForeignKey, String, DateTime, Boolean
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.sql import func
from docmintservice.repo.datasource import Base
import uuid

class Document(Base):
    __tablename__ = "documents"

    # Primary key
    document_id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Document info
    document_name = Column(String(255), nullable=True)
    folder_id = Column(PG_UUID(as_uuid=True), ForeignKey("folder.folder_id"), nullable=True)
    user_id = Column(String(255), ForeignKey("user.user_id"), nullable=False)
    document_url = Column(String(255), nullable=False)
    business_id = Column(String(255), nullable=True)

    # Metadata and additional info
    meta_data = Column(JSONB, nullable=True)  # Use JSONB for fast querying
    edit_history = Column(JSONB, nullable=True)
    deleted_by = Column(String(255), nullable=True)
    deleted_at = Column(DateTime, nullable=True)
    is_deleted = Column(Boolean, default=False, nullable=False)

    # Timestamps
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
