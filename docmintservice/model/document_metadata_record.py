from sqlalchemy import Column, String, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from docmintservice.repo.datasource import Base
import uuid

class DocumentMetaDataRecord(Base):
    __tablename__ = "document_metadata"

    metadata_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(String(255), ForeignKey("documents.document_id"), nullable=False, index=True)
    key = Column(String(100), nullable=False)  # Metadata field name (e.g., "authors", "supervisor")
    value = Column(JSON, nullable=False)       # Metadata value for this key
    # Removed created_at and updated_at columns