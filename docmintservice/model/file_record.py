# from sqlalchemy import Column, String, Text, BigInteger, ForeignKey, TIMESTAMP
# from sqlalchemy.sql import func
#
# from docmintservice.repo.datasource import Base
#
# class FileRecord(Base):
#     __tablename__ = "file"
#
#     file_id = Column(String, primary_key=True)  # No UUID
#     name = Column(Text, nullable=False)
#     folder_id = Column(String, ForeignKey("folder.folder_id", ondelete="CASCADE"))  # No UUID
#     # user_id = Column(String, ForeignKey("user.user_id"), nullable=False)
#     user_id = Column(String(255), ForeignKey("user.user_id"), nullable=False)
#     file_url = Column(Text, nullable=False)
#     file_size = Column(BigInteger)
#     file_type = Column(Text)
#     created_at = Column(TIMESTAMP, server_default=func.now())
#     updated_at = Column(TIMESTAMP, onupdate=func.now())

from sqlalchemy import Column, String, Text, BigInteger, ForeignKey, TIMESTAMP
from sqlalchemy.sql import func
from docmintservice.repo.datasource import Base

class FileRecord(Base):
    __tablename__ = "file"

    file_id = Column(String(255), primary_key=True)  # No UUID
    name = Column(Text, nullable=False)
    folder_id = Column(String(255), ForeignKey("folder.folder_id", ondelete="CASCADE"), nullable=True)
    user_id = Column(String(255), ForeignKey("user.user_id"), nullable=False)
    file_url = Column(Text, nullable=False)
    file_size = Column(BigInteger, nullable=True)
    file_type = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, onupdate=func.now())
