from sqlalchemy import Column, String, ForeignKey, TIMESTAMP, DateTime, func, JSON

from docmintservice.repo.datasource import Base


class DocumentReport(Base):
    __tablename__ = "document_report"

    report_id = Column(String, primary_key=True, index=True)
    document_id = Column(String, nullable=False)
    report_type = Column(String, nullable=False)
    data = Column(JSON, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

