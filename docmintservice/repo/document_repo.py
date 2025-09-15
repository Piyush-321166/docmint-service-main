import logging
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import or_, String
from docmintservice.model.document_record import Document as DocumentRecord  # SQLAlchemy model
from docmintservice.domain.document_meta import Document as PydanticDocument  # Pydantic model
from docmintservice.repo.datasource import DataSource
from docmintservice.model.document_metadata_record import DocumentMetaDataRecord
from datetime import datetime, timezone
import json
from docmintservice.domain.document_meta import DocumentMetaData
import uuid
from docmintservice.model.folder_record import FolderRecord


# -------------------- Logger Setup --------------------
logger = logging.getLogger("DocumentRepo")
logger.setLevel(logging.DEBUG)

if not logger.hasHandlers():
    ch = logging.StreamHandler()
    ch.setLevel(logging.DEBUG)
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    ch.setFormatter(formatter)
    logger.addHandler(ch)


# -------------------- Helper --------------------
def serialize_for_json(obj):
    if isinstance(obj, dict):
        return {k: serialize_for_json(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [serialize_for_json(i) for i in obj]
    elif isinstance(obj, datetime):
        return obj.isoformat()
    else:
        return obj

def build_pydantic_document(db_doc, meta_data):
    """Helper function to build PydanticDocument from database record"""
    doc_dict = db_doc.__dict__.copy()
    # Remove SQLAlchemy internal attributes
    doc_dict.pop('_sa_instance_state', None)
    doc_dict['meta_data'] = meta_data
    # Handle the new fields moved from metadata
    doc_dict['edit_history'] = getattr(db_doc, 'edit_history', None)
    doc_dict['deleted_by'] = getattr(db_doc, 'deleted_by', None)
    doc_dict['deleted_at'] = getattr(db_doc, 'deleted_at', None)
    doc_dict['is_deleted'] = getattr(db_doc, 'is_deleted', False)
    return PydanticDocument(**doc_dict)

def update_metadata_records(sess, document_id: str, metadata_updates: dict):
    """Helper function to update separate metadata records (only allowed fields)"""
    logger.debug(f"Updating metadata records for document {document_id}: {metadata_updates}")
    
    # Only update allowed fields in document_metadata table
    allowed_fields = ['supervisor', 'authors', 'keywords', 'date', 'published_by']
    filtered_updates = {k: v for k, v in metadata_updates.items() if k in allowed_fields}
    
    for key, value in filtered_updates.items():
        # Update separate metadata record
        record = sess.query(DocumentMetaDataRecord).filter(
            DocumentMetaDataRecord.document_id == document_id,
            DocumentMetaDataRecord.key == key
        ).first()
        
        if record:
            logger.debug(f"Updating existing metadata record for key '{key}' with value: {value}")
            record.value = serialize_for_json(value)
            # Removed updated_at assignment
        else:
            logger.debug(f"Creating new metadata record for key '{key}' with value: {value}")
            record = DocumentMetaDataRecord(
                document_id=document_id,
                key=key,
                value=serialize_for_json(value)
                # Removed created_at and updated_at assignments
            )
            sess.add(record)
    
    logger.debug(f"Finished updating metadata records for document {document_id}")


def apply_backward_compatibility(meta_data_dict):
    """Apply backward compatibility fixes to metadata dictionary."""
    # Handle backward compatibility: map 'author' to 'authors'
    if 'author' in meta_data_dict and 'authors' not in meta_data_dict:
        meta_data_dict['authors'] = meta_data_dict.pop('author')
    
    # Handle backward compatibility: convert supervisor string to list
    if 'supervisor' in meta_data_dict and isinstance(meta_data_dict['supervisor'], str):
        supervisor_value = meta_data_dict['supervisor']
        if ',' in supervisor_value:
            meta_data_dict['supervisor'] = [s.strip() for s in supervisor_value.split(',') if s.strip()]
        else:
            meta_data_dict['supervisor'] = [supervisor_value.strip()] if supervisor_value.strip() else []
    
    return meta_data_dict


# -------------------- Repo Class --------------------
class DocumentRepo:
    def __init__(self, db: DataSource):
        logger.debug("Initializing DocumentRepo with DataSource")
        self.db = db

    def create_document(self, document: PydanticDocument) -> PydanticDocument:
        logger.debug(f"Creating document with ID: {document.document_id}")
        try:
            with self.db.get_session() as sess:
                now = datetime.now(timezone.utc)

                meta_data_dict = None
                if document.meta_data:
                    meta_data_dict = (
                        document.meta_data.model_dump()
                        if hasattr(document.meta_data, "model_dump")
                        else document.meta_data
                    )
                    meta_data_dict = serialize_for_json(meta_data_dict)

                db_doc = DocumentRecord(
                    document_id=document.document_id,
                    document_name=document.document_name,
                    folder_id=document.folder_id,
                    document_url=document.document_url,
                    user_id=document.user_id,
                    business_id=document.business_id,
                    meta_data=meta_data_dict,
                    edit_history=getattr(document, 'edit_history', None),
                    deleted_by=getattr(document, 'deleted_by', None),
                    deleted_at=getattr(document, 'deleted_at', None),
                    is_deleted=getattr(document, 'is_deleted', False),
                    created_at=document.created_at or now,
                    updated_at=now
                )
                sess.add(db_doc)
                sess.commit()
                sess.refresh(db_doc)
                logger.info(f"Document created successfully with ID: {document.document_id}")
                return PydanticDocument.from_orm(db_doc)

        except Exception as e:
            logger.error(f"Failed to create document: {e}")
            raise

    def create_document_metadata(self, document_id: str, meta_data: dict):
        logger.debug(f"Saving metadata for document {document_id}")
        try:
            with self.db.get_session() as sess:
                # Only store allowed fields in document_metadata table
                allowed_fields = ['supervisor', 'authors', 'keywords', 'date', 'published_by']
                filtered_meta_data = {k: v for k, v in meta_data.items() if k in allowed_fields}
                
                # Store each metadata field as a separate row
                for key, value in filtered_meta_data.items():
                    # Serialize the value for JSON storage
                    value_serialized = serialize_for_json(value)
                    record = DocumentMetaDataRecord(
                        document_id=document_id,
                        key=key,
                        value=value_serialized
                        # Removed created_at and updated_at assignments
                    )
                    sess.add(record)
                sess.commit()
                logger.info(f"Created {len(filtered_meta_data)} metadata records for document {document_id}")
        except Exception as e:
            logger.error(f"Failed to save document metadata: {e}")
            raise

    def get_document_by_id(self, document_id: str) -> Optional[PydanticDocument]:
        logger.debug(f"Fetching document by ID: {document_id}")
        with self.db.get_session() as sess:
            db_doc = sess.query(DocumentRecord).filter(DocumentRecord.document_id == document_id).first()
            if db_doc:
                logger.debug(f"Found document {document_id}, main table meta_data: {db_doc.meta_data}")
                
                # Fetch all metadata records for this document
                metadata_records = sess.query(DocumentMetaDataRecord).filter(
                    DocumentMetaDataRecord.document_id == document_id
                ).all()
                
                logger.debug(f"Found {len(metadata_records)} metadata records for document {document_id}")
                
                # Convert metadata records back to a dictionary
                meta_data_dict = {}
                for record in metadata_records:
                    meta_data_dict[record.key] = record.value
                    logger.debug(f"Metadata record - key: {record.key}, value: {record.value}")
                
                logger.debug(f"Reconstructed meta_data from DB: {meta_data_dict}")
                
                # Apply backward compatibility fixes
                meta_data_dict = apply_backward_compatibility(meta_data_dict)
                
                # Create DocumentMetaData object
                meta_data = DocumentMetaData(**meta_data_dict)
                logger.debug(f"Created DocumentMetaData: {meta_data}")
                
                # Build the PydanticDocument with meta_data as a Pydantic model
                return build_pydantic_document(db_doc, meta_data)
            return None

    # def list_documents(self, user_id: str, business_id: Optional[str] = None) -> List[PydanticDocument]:
    #     logger.debug(f"Listing documents for user_id={user_id}, business_id={business_id}")
    #     with self.db.get_session() as sess:
    #         query = sess.query(DocumentRecord).filter(DocumentRecord.user_id == user_id)
    #         if business_id:
    #             query = query.filter(DocumentRecord.business_id == business_id)
    #         docs = query.all()
    #         return [PydanticDocument.from_orm(doc) for doc in docs]
    def list_documents(
            self, user_id: str, business_id: Optional[str] = None, include_deleted: bool = False
    ) -> List[PydanticDocument]:
        logger.debug(f"Listing documents for user_id={user_id}, business_id={business_id}")
        with self.db.get_session() as sess:
            # Start with base query
            query = sess.query(DocumentRecord).filter(DocumentRecord.user_id == user_id)
            if business_id:
                query = query.filter(DocumentRecord.business_id == business_id)
            
            # Get all documents first
            docs = query.all()
            
            # Filter out deleted documents if needed
            if not include_deleted:
                filtered_docs = []
                for doc in docs:
                    # Check if document is marked as deleted using the new field
                    is_deleted = getattr(doc, 'is_deleted', False)
                    
                    if not is_deleted:
                        filtered_docs.append(doc)
                docs = filtered_docs
            
            # Convert to PydanticDocument objects with proper metadata reconstruction
            result = []
            for doc in docs:
                # Fetch metadata records for this document
                metadata_records = sess.query(DocumentMetaDataRecord).filter(
                    DocumentMetaDataRecord.document_id == doc.document_id
                ).all()
                
                # Convert metadata records back to a dictionary
                meta_data_dict = {}
                for record in metadata_records:
                    meta_data_dict[record.key] = record.value
                
                # Apply backward compatibility fixes
                meta_data_dict = apply_backward_compatibility(meta_data_dict)
                
                # Create DocumentMetaData object
                meta_data = DocumentMetaData(**meta_data_dict)
                
                # Build the PydanticDocument with meta_data as a Pydantic model
                result.append(build_pydantic_document(doc, meta_data))
            
            return result

    def search_files(self, query: str, skip: int = 0, limit: int = 10) -> List[PydanticDocument]:
        logger.debug(f"Searching files with query='{query}', skip={skip}, limit={limit}")
        with self.db.get_session() as sess:
            results = []
            try:
                # Only treat as folder_id if query is a valid UUID
                folder_uuid = uuid.UUID(query)
                results = (
                    sess.query(DocumentRecord)
                    .filter(DocumentRecord.folder_id == folder_uuid)
                    .offset(skip)
                    .limit(limit)
                    .all()
                )
            except (ValueError, TypeError):
                # Not a UUID, search by document_name
                results = (
                    sess.query(DocumentRecord)
                    .filter(DocumentRecord.document_name.ilike(f"%{query}%"))
                    .offset(skip)
                    .limit(limit)
                    .all()
                )
            
            # Filter out deleted documents
            filtered_results = []
            for doc in results:
                # Check if document is marked as deleted using the new field
                is_deleted = getattr(doc, 'is_deleted', False)
                
                if not is_deleted:
                    filtered_results.append(doc)
            
            # Convert to PydanticDocument objects with proper metadata reconstruction
            result = []
            for doc in filtered_results:
                # Fetch metadata records for this document
                metadata_records = sess.query(DocumentMetaDataRecord).filter(
                    DocumentMetaDataRecord.document_id == doc.document_id
                ).all()
                
                # Convert metadata records back to a dictionary
                meta_data_dict = {}
                for record in metadata_records:
                    meta_data_dict[record.key] = record.value
                
                # Apply backward compatibility fixes
                meta_data_dict = apply_backward_compatibility(meta_data_dict)
                
                # Create DocumentMetaData object
                meta_data = DocumentMetaData(**meta_data_dict)
                
                # Build the PydanticDocument with meta_data as a Pydantic model
                doc_dict = doc.__dict__.copy()
                doc_dict['meta_data'] = meta_data
                result.append(PydanticDocument(**doc_dict))
            
            return result

    def search_folders(self, query: str, skip: int = 0, limit: int = 10) -> List[FolderRecord]:
        logger.debug(f"Searching folders with query='{query}', skip={skip}, limit={limit}")
        with self.db.get_session() as sess:
            results = (
                sess.query(FolderRecord)
                .filter(FolderRecord.name.ilike(f"%{query}%"))
                .offset(skip)
                .limit(limit)
                .all()
            )
            return results

    def search_files_by_folder_author_keywords(self, query: str, skip: int = 0, limit: int = 10) -> List[PydanticDocument]:
        logger.debug(f"Searching files by folder name, author, or keywords with query='{query}', skip={skip}, limit={limit}")
        with self.db.get_session() as sess:
            q = sess.query(DocumentRecord).join(FolderRecord, DocumentRecord.folder_id == FolderRecord.folder_id)
            # Folder name search
            folder_filter = FolderRecord.name.ilike(f"%{query}%")
            # Authors/keywords search (case-insensitive, array-aware)
            from sqlalchemy import text, or_
            author_filter = text(
                "EXISTS (SELECT 1 FROM jsonb_array_elements_text(documents.meta_data->'authors') AS author WHERE lower(author) LIKE :author_query)"
            )
            keyword_filter = text(
                "EXISTS (SELECT 1 FROM jsonb_array_elements_text(documents.meta_data->'keywords') AS keyword WHERE lower(keyword) LIKE :keyword_query)"
            )
            q = q.filter(
                or_(
                    folder_filter,
                    author_filter,
                    keyword_filter
                )
            )
            q = q.params(
                author_query=f"%{query.lower()}%",
                keyword_query=f"%{query.lower()}%"
            )
            q = q.offset(skip).limit(limit)
            docs = q.all()
            
            # Filter out deleted documents using the new field
            filtered_docs = []
            for doc in docs:
                # Check if document is marked as deleted using the new field
                is_deleted = getattr(doc, 'is_deleted', False)
                
                if not is_deleted:
                    filtered_docs.append(doc)
            
            # Convert to PydanticDocument objects with proper metadata reconstruction
            result = []
            for doc in filtered_docs:
                # Fetch metadata records for this document
                metadata_records = sess.query(DocumentMetaDataRecord).filter(
                    DocumentMetaDataRecord.document_id == doc.document_id
                ).all()
                
                # Convert metadata records back to a dictionary
                meta_data_dict = {}
                for record in metadata_records:
                    meta_data_dict[record.key] = record.value
                
                # Handle backward compatibility: map 'author' to 'authors'
                if 'author' in meta_data_dict and 'authors' not in meta_data_dict:
                    meta_data_dict['authors'] = meta_data_dict.pop('author')
                
                # Create DocumentMetaData object
                meta_data = DocumentMetaData(**meta_data_dict)
                
                # Build the PydanticDocument with meta_data as a Pydantic model
                doc_dict = doc.__dict__.copy()
                doc_dict['meta_data'] = meta_data
                result.append(PydanticDocument(**doc_dict))
            
            return result

    def search_metadata_field(self, meta_field: str, query: str, limit: int = 10, user_id: Optional[str] = None):
        logger.debug(f"Searching metadata field '{meta_field}' for query='{query}', limit={limit}, user_id={user_id}")
        with self.db.get_session() as sess:
            from docmintservice.model.document_record import Document as DocumentRecord
            from docmintservice.model.document_metadata_record import DocumentMetaDataRecord
            # Join documents and metadata
            q = sess.query(DocumentRecord).join(DocumentMetaDataRecord, DocumentRecord.document_id == DocumentMetaDataRecord.document_id)
            # Filter by user_id if provided
            if user_id:
                q = q.filter(DocumentRecord.user_id == user_id)
            # JSON field search (PostgreSQL syntax)
            # For array fields (authors, keywords), use @> or ilike any
            if meta_field in ["authors", "keywords"]:
                q = q.filter(DocumentMetaDataRecord.value[meta_field].cast(String).ilike(f"%{query}%"))
            else:
                q = q.filter(DocumentMetaDataRecord.value[meta_field].cast(String).ilike(f"%{query}%"))
            q = q.limit(limit)
            docs = q.all()
            
            # Filter out deleted documents using the new field
            filtered_docs = []
            for doc in docs:
                # Check if document is marked as deleted using the new field
                is_deleted = getattr(doc, 'is_deleted', False)
                
                if not is_deleted:
                    filtered_docs.append(doc)
            
            # Convert to PydanticDocument objects with proper metadata reconstruction
            result = []
            for doc in filtered_docs:
                # Fetch metadata records for this document
                metadata_records = sess.query(DocumentMetaDataRecord).filter(
                    DocumentMetaDataRecord.document_id == doc.document_id
                ).all()
                
                # Convert metadata records back to a dictionary
                meta_data_dict = {}
                for record in metadata_records:
                    meta_data_dict[record.key] = record.value
                
                # Handle backward compatibility: map 'author' to 'authors'
                if 'author' in meta_data_dict and 'authors' not in meta_data_dict:
                    meta_data_dict['authors'] = meta_data_dict.pop('author')
                
                # Create DocumentMetaData object
                meta_data = DocumentMetaData(**meta_data_dict)
                
                # Build the PydanticDocument with meta_data as a Pydantic model
                doc_dict = doc.__dict__.copy()
                doc_dict['meta_data'] = meta_data
                result.append(PydanticDocument(**doc_dict))
            
            return result

    def get_document_metadata_by_document_id(self, document_id: str):
        logger.debug(f"Fetching metadata for document {document_id}")
        with self.db.get_session() as sess:
            records = sess.query(DocumentMetaDataRecord).filter(DocumentMetaDataRecord.document_id == document_id).all()
            # Convert to dictionary format
            meta_data_dict = {}
            for record in records:
                meta_data_dict[record.key] = record.value
            return meta_data_dict

    def update_document_metadata(self, document_id: str, meta_data: dict):
        logger.debug(f"Updating metadata for document {document_id}")
        with self.db.get_session() as sess:
            # Update each metadata field
            for key, value in meta_data.items():
                # Check if this key already exists
                record = sess.query(DocumentMetaDataRecord).filter(
                    DocumentMetaDataRecord.document_id == document_id,
                    DocumentMetaDataRecord.key == key
                ).first()
                
                if record:
                    # Update existing record
                    record.value = serialize_for_json(value)
                    # Removed updated_at assignment
                else:
                    # Create new record
                    record = DocumentMetaDataRecord(
                        document_id=document_id,
                        key=key,
                        value=serialize_for_json(value)
                        # Removed created_at and updated_at assignments
                    )
                    sess.add(record)
            
            sess.commit()
            logger.info(f"Metadata updated for document {document_id}")
            return True

    def add_edit_history(self, document_id: str, edit_entry: dict) -> Optional[PydanticDocument]:
        logger.debug(f"Adding edit history for document {document_id}")
        with self.db.get_session() as sess:
            db_doc = sess.query(DocumentRecord).filter(DocumentRecord.document_id == document_id).first()
            if not db_doc:
                logger.warning(f"Document {document_id} not found for edit history")
                return None

            # Update edit_history field in documents table
            edit_history = db_doc.edit_history or []
            edit_history.append(edit_entry)
            db_doc.edit_history = edit_history
            db_doc.updated_at = datetime.now(timezone.utc)
            
            # Force SQLAlchemy to detect the change
            from sqlalchemy.orm.attributes import flag_modified
            flag_modified(db_doc, "edit_history")
            logger.debug("Marked edit_history field as modified")
            
            sess.commit()
            sess.refresh(db_doc)
            logger.info(f"Edit history added for document {document_id}")
            # Return document with properly reconstructed metadata from separate records
            return self.get_document_by_id(document_id)

    def soft_delete_document(self, document_id: str, deleted_by: str) -> Optional[PydanticDocument]:
        logger.debug(f"Soft deleting document {document_id} by user {deleted_by}")
        with self.db.get_session() as sess:
            db_doc = sess.query(DocumentRecord).filter(DocumentRecord.document_id == document_id).first()
            if not db_doc:
                logger.warning(f"Document {document_id} not found for deletion")
                return None

            logger.debug(f"Found document {document_id}, current meta_data: {db_doc.meta_data}")

            # Update new fields in documents table
            now = datetime.now(timezone.utc)
            db_doc.is_deleted = True
            db_doc.deleted_at = now
            db_doc.deleted_by = deleted_by
            db_doc.updated_at = now
            
            logger.debug(f"Updated document fields - is_deleted: {db_doc.is_deleted}, deleted_at: {db_doc.deleted_at}, deleted_by: {db_doc.deleted_by}")
            
            logger.debug(f"Set document meta_data: {db_doc.meta_data}")
            
            # Force SQLAlchemy to detect the changes
            from sqlalchemy.orm.attributes import flag_modified
            flag_modified(db_doc, "is_deleted")
            flag_modified(db_doc, "deleted_at")
            flag_modified(db_doc, "deleted_by")
            logger.debug("Marked deletion fields as modified")
            
            sess.commit()
            sess.refresh(db_doc)
            logger.info(f"Document {document_id} marked as deleted")
            
            # Verify the deletion was saved
            logger.debug(f"After commit, document meta_data: {db_doc.meta_data}")
            
            # Double-check by querying the database directly
            verification_doc = sess.query(DocumentRecord).filter(DocumentRecord.document_id == document_id).first()
            if verification_doc:
                logger.debug(f"Verification query - document is_deleted: {verification_doc.is_deleted}")
                # Check if the main table was updated correctly
                if verification_doc.is_deleted:
                    logger.info(f"✅ Main document table updated successfully - is_deleted: {verification_doc.is_deleted}")
                else:
                    logger.warning(f"❌ Main document table NOT updated - is_deleted: {verification_doc.is_deleted}")
                    # Fallback: Use direct SQLAlchemy update if ORM update failed
                    logger.info("Attempting fallback SQLAlchemy update...")
                    from sqlalchemy import update
                    stmt = update(DocumentRecord).where(DocumentRecord.document_id == document_id).values(
                        is_deleted=True,
                        deleted_at=now,
                        deleted_by=deleted_by,
                        updated_at=now
                    )
                    sess.execute(stmt)
                    sess.commit()
                    logger.info("Fallback SQLAlchemy update completed")
            else:
                logger.warning(f"Could not find document {document_id} for verification")
            
            # Return document with properly reconstructed metadata from separate records
            return self.get_document_by_id(document_id)

    def hard_delete_document(self, document_id: str, deleted_by: str) -> Optional[PydanticDocument]:
        """Hard delete a document - permanently remove it from the database"""
        logger.debug(f"Hard deleting document {document_id} by user {deleted_by}")
        with self.db.get_session() as sess:
            # First get the document to return it before deletion
            db_doc = sess.query(DocumentRecord).filter(DocumentRecord.document_id == document_id).first()
            if not db_doc:
                logger.warning(f"Document {document_id} not found for deletion")
                return None

            # Get document data before deletion for response
            doc_data = build_pydantic_document(db_doc, None)  # We don't need metadata for deletion response
            
            # Delete all metadata records for this document
            metadata_deleted = sess.query(DocumentMetaDataRecord).filter(
                DocumentMetaDataRecord.document_id == document_id
            ).delete()
            logger.debug(f"Deleted {metadata_deleted} metadata records for document {document_id}")
            
            # Delete the main document record
            sess.delete(db_doc)
            sess.commit()
            
            logger.info(f"Document {document_id} permanently deleted from database")
            return doc_data

    def update_document(self, document: PydanticDocument) -> PydanticDocument:
        logger.debug(f"Updating document with ID: {document.document_id}")
        with self.db.get_session() as sess:
            db_doc = sess.query(DocumentRecord).filter(DocumentRecord.document_id == document.document_id).first()
            if not db_doc:
                logger.warning(f"Document {document.document_id} not found for update")
                raise Exception("Document not found")
            # Update fields as needed
            db_doc.document_name = document.document_name
            db_doc.folder_id = document.folder_id
            db_doc.document_url = document.document_url
            db_doc.user_id = document.user_id
            db_doc.business_id = document.business_id
            db_doc.meta_data = serialize_for_json(document.meta_data.model_dump() if hasattr(document.meta_data, "model_dump") else document.meta_data)
            # Update new fields moved from metadata
            db_doc.edit_history = getattr(document, 'edit_history', None)
            db_doc.deleted_by = getattr(document, 'deleted_by', None)
            db_doc.deleted_at = getattr(document, 'deleted_at', None)
            db_doc.is_deleted = getattr(document, 'is_deleted', False)
            db_doc.updated_at = datetime.now(timezone.utc)
            sess.commit()
            sess.refresh(db_doc)
            logger.info(f"Document {document.document_id} updated")
            return PydanticDocument.from_orm(db_doc)            
