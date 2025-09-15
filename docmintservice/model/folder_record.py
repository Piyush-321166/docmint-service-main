from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from docmintservice.repo.datasource import Base
from sqlalchemy.dialects.postgresql import UUID
import uuid


class FolderRecord(Base):
    __tablename__ = "folder"

    folder_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    parent_id = Column(UUID(as_uuid=True), ForeignKey("folder.folder_id"), nullable=True)  # ✅ Fixed to UUID
    user_id = Column(String(255), ForeignKey("user.user_id"), nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

