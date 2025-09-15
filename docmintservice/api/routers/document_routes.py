import os
import json
from uuid import UUID, uuid4
from typing import Optional, List as TypingList
from datetime import datetime, timezone
import logging
import json
from fastapi import Body

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Body

from docmintservice.domain.document_meta import DocumentMetaData, PublishedMeta
from docmintservice.domain.document_req_res import (
    DocumentUploadResponse,
    GetFileListRequest,
    GetFileListResponse,
    DocumentResponse  # use this response model
)
from docmintservice.domain.document import Document  # Used internally
from docmintservice.repo.user_repo import UserRepo
from docmintservice.repo.document_repo import DocumentRepo
from docmintservice.repo.datasource import DataSource
from docmintservice.service.auth_service import AuthService
from docmintservice.service.document_service import DocumentService
from docmintservice.api.routers.auth_routes import get_authorization_token
from docmintservice.settings import settings
from docmintservice.utils import loggerutil
from docmintservice.repo.folder_repo import FolderRepo
from docmintservice.model.folder_record import FolderRecord
from pydantic import BaseModel
from typing import Dict, Any, Optional

class DocumentMetaDataUpdateRequest(BaseModel):
    meta_data: Dict[str, Any]

router = APIRouter(prefix="/documents", tags=["Documents"])

db = DataSource()
user_repo = UserRepo(db=db)
document_repo = DocumentRepo(db=db)
auth_service = AuthService.get_instance()
document_service = DocumentService(
    repo=document_repo,
    minio_host=settings.MINIO_HOST,
    access_key=settings.BUCKET_ACCESS_KEY,
    secret_key=settings.BUCKET_SECRET_KEY,
    bucket_name=settings.BUCKET_NAME
)
folder_repo = FolderRepo(db=db)
logger = loggerutil.get_logger(__name__)

STATIC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../static"))
os.makedirs(STATIC_DIR, exist_ok=True)

class DocumentUpdateRequest(BaseModel):
    authors: Optional[TypingList[str]] = None
    keywords: Optional[TypingList[str]] = None

class DocumentEditRequest(BaseModel):
    description: Optional[str] = None
    authors: Optional[TypingList[str]] = None
    keywords: Optional[TypingList[str]] = None
    supervisor: Optional[TypingList[str]] = None

@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    folder_id: UUID = Form(...),
    document_name: Optional[str] = Form(None),
    business_id: Optional[str] = Form(None),
    authors: Optional[TypingList[str]] = Form(None),
    supervisor: Optional[TypingList[str]] = Form(None),
    published_date: Optional[str] = Form(None),
    published_by_email: Optional[str] = Form(None),
    keywords: Optional[TypingList[str]] = Form(None),
    authorization: str = Depends(get_authorization_token)
):
    try:
        logger.info("File upload request received")

        # --- Parse Authors and Keywords ---
        # Handle both list format and comma-separated string format
        logger.debug(f"Raw authors input: {authors} (type: {type(authors)})")
        logger.debug(f"Raw keywords input: {keywords} (type: {type(keywords)})")
        
        # Process authors
        authors_list = None
        if authors:
            logger.debug(f"Authors: {authors}")
            logger.debug(f"Authors type: {type(authors)}")
            if isinstance(authors, list):
                # If it's already a list, process each item
                authors_list = []
                for author_item in authors:
                    if isinstance(author_item, str):
                        # Handle malformed JSON strings from frontend
                        if author_item.startswith('[') and author_item.endswith(']'):
                            try:
                                # Try to parse as JSON array
                                import json
                                parsed = json.loads(author_item)
                                if isinstance(parsed, list):
                                    authors_list.extend([str(item).strip() for item in parsed if str(item).strip()])
                                else:
                                    authors_list.append(author_item.strip())
                            except json.JSONDecodeError:
                                # If JSON parsing fails, split by comma
                                authors_list.extend([a.strip() for a in author_item.split(",") if a.strip()])
                        else:
                            # Split each item by comma in case it contains multiple authors
                            authors_list.extend([a.strip() for a in author_item.split(",") if a.strip()])
                    else:
                        authors_list.append(str(author_item))
                logger.debug(f"Authors processed from list: {authors_list}")
            elif isinstance(authors, str):
                # If it's a string, split by comma
                authors_list = [author.strip() for author in authors.split(",") if author.strip()]
                logger.debug(f"Authors split from string: {authors_list}")
        else:
            authors_list = None
            logger.debug("Authors is None")
            
        # Process keywords
        keywords_list = None
        if keywords:
            if isinstance(keywords, list):
                # If it's already a list, process each item
                keywords_list = []
                for keyword_item in keywords:
                    if isinstance(keyword_item, str):
                        # Handle malformed JSON strings from frontend
                        if keyword_item.startswith('[') and keyword_item.endswith(']'):
                            try:
                                # Try to parse as JSON array
                                import json
                                parsed = json.loads(keyword_item)
                                if isinstance(parsed, list):
                                    keywords_list.extend([str(item).strip() for item in parsed if str(item).strip()])
                                else:
                                    keywords_list.append(keyword_item.strip())
                            except json.JSONDecodeError:
                                # If JSON parsing fails, split by comma
                                keywords_list.extend([k.strip() for k in keyword_item.split(",") if k.strip()])
                        else:
                            # Split each item by comma in case it contains multiple keywords
                            keywords_list.extend([k.strip() for k in keyword_item.split(",") if k.strip()])
                    else:
                        keywords_list.append(str(keyword_item))
                logger.debug(f"Keywords processed from list: {keywords_list}")
            elif isinstance(keywords, str):
                # If it's a string, split by comma
                keywords_list = [keyword.strip() for keyword in keywords.split(",") if keyword.strip()]
                logger.debug(f"Keywords split from string: {keywords_list}")
        else:
            keywords_list = None
            logger.debug("Keywords is None")
            
        # Process supervisors
        supervisors_list = None
        if supervisor:
            logger.debug(f"Supervisors: {supervisor}")
            logger.debug(f"Supervisors type: {type(supervisor)}")
            if isinstance(supervisor, list):
                # If it's already a list, process each item
                supervisors_list = []
                for supervisor_item in supervisor:
                    if isinstance(supervisor_item, str):
                        # Handle malformed JSON strings from frontend
                        if supervisor_item.startswith('[') and supervisor_item.endswith(']'):
                            try:
                                # Try to parse as JSON array
                                import json
                                parsed = json.loads(supervisor_item)
                                if isinstance(parsed, list):
                                    supervisors_list.extend([str(item).strip() for item in parsed if str(item).strip()])
                                else:
                                    supervisors_list.append(supervisor_item.strip())
                            except json.JSONDecodeError:
                                # If JSON parsing fails, split by comma
                                supervisors_list.extend([s.strip() for s in supervisor_item.split(",") if s.strip()])
                        else:
                            # Split each item by comma in case it contains multiple supervisors
                            supervisors_list.extend([s.strip() for s in supervisor_item.split(",") if s.strip()])
                    else:
                        supervisors_list.append(str(supervisor_item))
                logger.debug(f"Supervisors processed from list: {supervisors_list}")
            elif isinstance(supervisor, str):
                # If it's a string, split by comma
                supervisors_list = [supervisor_item.strip() for supervisor_item in supervisor.split(",") if supervisor_item.strip()]
                logger.debug(f"Supervisors split from string: {supervisors_list}")
        else:
            supervisors_list = None
            logger.debug("Supervisors is None")
            
        logger.debug(f"Final processed authors: {authors_list}, keywords: {keywords_list}, supervisors: {supervisors_list}")

        # --- Authenticate ---
        auth_res = auth_service.authorize(authorization)
        if auth_res.error or not getattr(auth_res, "session", None) or not getattr(auth_res.session, "user", None):
            logger.warning(" Invalid or expired token")
            raise HTTPException(status_code=401, detail="Invalid or expired token")

        auth_user_id = getattr(auth_res.session.user, "user_id", None)
        if not auth_user_id:
            logger.warning(" Missing user_id in session")
            raise HTTPException(status_code=401, detail="Unauthorized")

        # --- Parse Published Date ---
        parsed_date = None
        if published_date:
            try:
                parsed_date = datetime.fromisoformat(published_date)
            except ValueError:
                logger.warning("Invalid date format")
                raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")

        # --- Metadata Object ---
        published_by = PublishedMeta(
            name=auth_user_id,
            email=published_by_email or None
        )
        meta_data_object = DocumentMetaData(
            authors=authors_list,
            supervisor=supervisors_list,
            date=parsed_date,
            published_by=published_by,
            keywords=keywords_list
        )
        meta_data_dict = meta_data_object.model_dump()
        logger.debug(f"Meta_data_dict: {meta_data_dict}")
        logger.debug(f"Meta_data_dict: {meta_data_dict}")

        # --- Save File Locally ---
        file_name = file.filename
        file_path = f"/tmp/{file_name}"
        with open(file_path, "wb") as f:
            f.write(await file.read())
        logger.info(f" File saved temporarily to: {file_path}")

        # --- Validate Folder ---
        with db.get_session() as session:
            folder = session.query(FolderRecord).filter_by(folder_id=folder_id).first()
            if not folder:
                logger.warning(f"Folder with ID {folder_id} not found")
                raise HTTPException(status_code=400, detail=f"Folder with ID {folder_id} does not exist")

        # --- Construct Document ---
        document = Document(
            document_id=str(uuid4()),
            document_name=document_name or file_name,
            folder_id=folder_id,
            document_url=f"docmintai1/{file_name}",  # Change to match MinIO or your actual S3 path
            user_id=auth_user_id,
            business_id=business_id or None,
            meta_data=meta_data_object
        )
        logger.debug(f"Document object created: {document}")

        # --- Save via Service ---
        doc = document_service.upload_document(document, file_path)
        logger.info(" Document uploaded successfully")

        # Ensure meta_data is a DocumentMetaData instance for the response
        logger.debug(f"Meta_data_object type: {type(meta_data_object)}")
        logger.debug(f"Meta_data_object content: {meta_data_object}")
        
        if isinstance(meta_data_object, dict):
            meta_data_response = DocumentMetaData(**meta_data_object)
        else:
            meta_data_response = meta_data_object
            
        logger.debug(f"Meta_data_response type: {type(meta_data_response)}")
        logger.debug(f"Meta_data_response content: {meta_data_response}")
        logger.debug(f"Meta_data_response.authors: {getattr(meta_data_response, 'authors', None)}")

        return DocumentUploadResponse(
            document_id=doc.document_id,
            document_url=doc.document_url,
            message="Upload successful",
            meta_data=meta_data_response
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.exception(" Unexpected error during document upload")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.post("/test-upload", response_model=DocumentUploadResponse)
async def test_upload_debug(
    authors: Optional[TypingList[str]] = Form(None),
    keywords: Optional[TypingList[str]] = Form(None),
    supervisor: Optional[TypingList[str]] = Form(None),
    authorization: str = Depends(get_authorization_token)
):
    """Test endpoint to debug upload parsing."""
    try:
        logger.info("=== TEST UPLOAD DEBUG ===")
        logger.info(f"Raw authors: {authors} (type: {type(authors)})")
        logger.info(f"Raw keywords: {keywords} (type: {type(keywords)})")
        logger.info(f"Raw supervisors: {supervisor} (type: {type(supervisor)})")
        
        # Parse authors
        authors_list = None
        if authors:
            if isinstance(authors, list):
                # If it's already a list, process each item
                authors_list = []
                for author_item in authors:
                    if isinstance(author_item, str):
                        # Handle malformed JSON strings from frontend
                        if author_item.startswith('[') and author_item.endswith(']'):
                            try:
                                # Try to parse as JSON array
                                import json
                                parsed = json.loads(author_item)
                                if isinstance(parsed, list):
                                    authors_list.extend([str(item).strip() for item in parsed if str(item).strip()])
                                else:
                                    authors_list.append(author_item.strip())
                            except json.JSONDecodeError:
                                # If JSON parsing fails, split by comma
                                authors_list.extend([a.strip() for a in author_item.split(",") if a.strip()])
                        else:
                            # Split each item by comma in case it contains multiple authors
                            authors_list.extend([a.strip() for a in author_item.split(",") if a.strip()])
                    else:
                        authors_list.append(str(author_item))
            elif isinstance(authors, str):
                # If it's a string, split by comma
                authors_list = [author.strip() for author in authors.split(",") if author.strip()]
            
        # Parse keywords
        keywords_list = None
        if keywords:
            if isinstance(keywords, list):
                # If it's already a list, process each item
                keywords_list = []
                for keyword_item in keywords:
                    if isinstance(keyword_item, str):
                        # Handle malformed JSON strings from frontend
                        if keyword_item.startswith('[') and keyword_item.endswith(']'):
                            try:
                                # Try to parse as JSON array
                                import json
                                parsed = json.loads(keyword_item)
                                if isinstance(parsed, list):
                                    keywords_list.extend([str(item).strip() for item in parsed if str(item).strip()])
                                else:
                                    keywords_list.append(keyword_item.strip())
                            except json.JSONDecodeError:
                                # If JSON parsing fails, split by comma
                                keywords_list.extend([k.strip() for k in keyword_item.split(",") if k.strip()])
                        else:
                            # Split each item by comma in case it contains multiple keywords
                            keywords_list.extend([k.strip() for k in keyword_item.split(",") if k.strip()])
                    else:
                        keywords_list.append(str(keyword_item))
            elif isinstance(keywords, str):
                # If it's a string, split by comma
                keywords_list = [keyword.strip() for keyword in keywords.split(",") if keyword.strip()]
            
        # Parse supervisors
        supervisors_list = None
        if supervisor:
            if isinstance(supervisor, list):
                # If it's already a list, process each item
                supervisors_list = []
                for supervisor_item in supervisor:
                    if isinstance(supervisor_item, str):
                        # Handle malformed JSON strings from frontend
                        if supervisor_item.startswith('[') and supervisor_item.endswith(']'):
                            try:
                                # Try to parse as JSON array
                                import json
                                parsed = json.loads(supervisor_item)
                                if isinstance(parsed, list):
                                    supervisors_list.extend([str(item).strip() for item in parsed if str(item).strip()])
                                else:
                                    supervisors_list.append(supervisor_item.strip())
                            except json.JSONDecodeError:
                                # If JSON parsing fails, split by comma
                                supervisors_list.extend([s.strip() for s in supervisor_item.split(",") if s.strip()])
                        else:
                            # Split each item by comma in case it contains multiple supervisors
                            supervisors_list.extend([s.strip() for s in supervisor_item.split(",") if s.strip()])
                    else:
                        supervisors_list.append(str(supervisor_item))
            elif isinstance(supervisor, str):
                # If it's a string, split by comma
                supervisors_list = [supervisor_item.strip() for supervisor_item in supervisor.split(",") if supervisor_item.strip()]
            
        logger.info(f"Parsed authors: {authors_list}")
        logger.info(f"Parsed keywords: {keywords_list}")
        logger.info(f"Parsed supervisors: {supervisors_list}")
        
        # Create metadata object
        meta_data_object = DocumentMetaData(
            authors=authors_list,
            supervisor=supervisors_list,
            keywords=keywords_list
        )
        
        logger.info(f"Created metadata object: {meta_data_object}")
        logger.info(f"Metadata authors: {meta_data_object.authors}")
        logger.info(f"Metadata keywords: {meta_data_object.keywords}")
        logger.info(f"Metadata supervisors: {meta_data_object.supervisor}")
        
        # Return test response
        return DocumentUploadResponse(
            document_id="test-id",
            document_url="test-url",
            message="Test successful",
            meta_data=meta_data_object
        )
        
    except Exception as e:
        logger.exception("Test upload error")
        raise HTTPException(status_code=500, detail=f"Test failed: {str(e)}")


@router.patch("/{document_id}/edit", response_model=DocumentResponse)
def edit_document(
    document_id: str,
    edit: DocumentEditRequest,
    authorization: str = Depends(get_authorization_token)
):
    try:
        logger.info(f"Editing document: {document_id}")
        auth_res = auth_service.authorize(authorization)
        user_id = getattr(auth_res.session.user, "user_id", None) if auth_res.session and getattr(auth_res.session, "user", None) else None
        if not user_id:
            raise HTTPException(status_code=401, detail="Unauthorized")

        doc = document_repo.get_document_by_id(document_id)
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")

        # Fetch metadata record
        meta_record = document_repo.get_document_metadata_by_document_id(document_id)
        if not meta_record:
            raise HTTPException(status_code=404, detail="Document metadata not found")

        # Get current metadata
        meta_data = meta_record or {}
        
        # Process and update authors if provided
        if edit.authors is not None:
            # Process authors similar to upload endpoint
            authors_list = None
            if edit.authors:
                if isinstance(edit.authors, list):
                    authors_list = []
                    for author_item in edit.authors:
                        if isinstance(author_item, str):
                            if author_item.startswith('[') and author_item.endswith(']'):
                                try:
                                    import json
                                    parsed = json.loads(author_item)
                                    if isinstance(parsed, list):
                                        authors_list.extend([str(item).strip() for item in parsed if str(item).strip()])
                                    else:
                                        authors_list.append(author_item.strip())
                                except json.JSONDecodeError:
                                    authors_list.extend([a.strip() for a in author_item.split(",") if a.strip()])
                            else:
                                authors_list.extend([a.strip() for a in author_item.split(",") if a.strip()])
                        else:
                            authors_list.append(str(author_item))
                elif isinstance(edit.authors, str):
                    authors_list = [author.strip() for author in edit.authors.split(",") if author.strip()]
            
            meta_data['authors'] = authors_list
            logger.debug(f"Updated authors to: {authors_list}")
        
        # Process and update keywords if provided
        if edit.keywords is not None:
            # Process keywords similar to upload endpoint
            keywords_list = None
            if edit.keywords:
                if isinstance(edit.keywords, list):
                    keywords_list = []
                    for keyword_item in edit.keywords:
                        if isinstance(keyword_item, str):
                            if keyword_item.startswith('[') and keyword_item.endswith(']'):
                                try:
                                    import json
                                    parsed = json.loads(keyword_item)
                                    if isinstance(parsed, list):
                                        keywords_list.extend([str(item).strip() for item in parsed if str(item).strip()])
                                    else:
                                        keywords_list.append(keyword_item.strip())
                                except json.JSONDecodeError:
                                    keywords_list.extend([k.strip() for k in keyword_item.split(",") if k.strip()])
                            else:
                                keywords_list.extend([k.strip() for k in keyword_item.split(",") if k.strip()])
                        else:
                            keywords_list.append(str(keyword_item))
                elif isinstance(edit.keywords, str):
                    keywords_list = [keyword.strip() for keyword in edit.keywords.split(",") if keyword.strip()]
            
            meta_data['keywords'] = keywords_list
            logger.debug(f"Updated keywords to: {keywords_list}")
        
        # Process and update supervisors if provided
        if edit.supervisor is not None:
            # Process supervisors similar to upload endpoint
            supervisors_list = None
            if edit.supervisor:
                if isinstance(edit.supervisor, list):
                    supervisors_list = []
                    for supervisor_item in edit.supervisor:
                        if isinstance(supervisor_item, str):
                            if supervisor_item.startswith('[') and supervisor_item.endswith(']'):
                                try:
                                    import json
                                    parsed = json.loads(supervisor_item)
                                    if isinstance(parsed, list):
                                        supervisors_list.extend([str(item).strip() for item in parsed if str(item).strip()])
                                    else:
                                        supervisors_list.append(supervisor_item.strip())
                                except json.JSONDecodeError:
                                    supervisors_list.extend([s.strip() for s in supervisor_item.split(",") if s.strip()])
                            else:
                                supervisors_list.extend([s.strip() for s in supervisor_item.split(",") if s.strip()])
                        else:
                            supervisors_list.append(str(supervisor_item))
                elif isinstance(edit.supervisor, str):
                    supervisors_list = [supervisor_item.strip() for supervisor_item in edit.supervisor.split(",") if supervisor_item.strip()]
            
            meta_data['supervisor'] = supervisors_list
            logger.debug(f"Updated supervisors to: {supervisors_list}")

        # Update user (removed timestamp fields from metadata)
        now = datetime.now(timezone.utc)
        
        # Create edit history entry
        edit_entry = {
            "edited_at": now.isoformat(),
            "edited_by": user_id,
            "description": edit.description
        }
        
        # Add to edit history - ensure it's always a list
        if 'edit_history' not in meta_data or meta_data['edit_history'] is None:
            meta_data['edit_history'] = []
        elif not isinstance(meta_data['edit_history'], list):
            # If edit_history exists but is not a list, convert it to a list
            meta_data['edit_history'] = [meta_data['edit_history']]
        meta_data['edit_history'].append(edit_entry)
        
        logger.debug(f"Final metadata to save: {meta_data}")

        # Save updated metadata
        document_repo.update_document_metadata(document_id, meta_data)

        # Also update the main document table's meta_data column
        doc.meta_data = meta_data
        doc.updated_at = now
        document_repo.update_document(doc)

        logger.info("Document edit completed successfully")
        
        # Return updated document by fetching fresh data
        updated_doc = document_repo.get_document_by_id(document_id)
        if not updated_doc:
            raise HTTPException(status_code=404, detail="Document not found after update")
            
        # Map document_name to name for DocumentResponse
        doc_data = updated_doc.model_dump()
        if 'document_name' in doc_data and 'name' not in doc_data:
            doc_data['name'] = doc_data['document_name']
        return DocumentResponse(**doc_data)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Error editing document")
        raise HTTPException(status_code=500, detail="Failed to edit document")

        
@router.delete("/{document_id}/delete", response_model=DocumentResponse)
def delete_document(
    document_id: str,
    authorization: str = Depends(get_authorization_token)
):
    try:
        logger.info(f"=== DELETE REQUEST RECEIVED ===")
        logger.info(f"Document ID: {document_id}")
        logger.info(f"Authorization header: {authorization[:50]}..." if authorization else "No authorization header")
        
        # Validate document_id
        if not document_id or not document_id.strip():
            logger.warning("Invalid document_id provided")
            raise HTTPException(status_code=400, detail="Invalid document ID")
        
        # Authorize user
        try:
            logger.info("Attempting to authorize user...")
            auth_res = auth_service.authorize(authorization)
            user_id = getattr(auth_res.session.user, "user_id", None) if auth_res.session and getattr(auth_res.session, "user", None) else None
            logger.info(f"Authorization successful. User ID: {user_id}")
            if not user_id:
                logger.warning("Unauthorized access attempt")
                raise HTTPException(status_code=401, detail="Unauthorized")
        except Exception as auth_error:
            logger.error(f"Authorization error: {auth_error}")
            raise HTTPException(status_code=401, detail="Invalid authorization token")

        # Perform soft delete (mark as deleted but keep in database)
        try:
            logger.info(f"Attempting to soft delete document {document_id}...")
            deleted_doc = document_repo.soft_delete_document(document_id, user_id)
            if not deleted_doc:
                logger.warning(f"Document not found: {document_id}")
                raise HTTPException(status_code=404, detail="Document not found")
            logger.info(f"Document {document_id} successfully marked as deleted")
        except HTTPException:
            # Re-raise HTTP exceptions (like 404) as-is
            raise
        except Exception as delete_error:
            logger.error(f"Database error during deletion: {delete_error}")
            raise HTTPException(status_code=500, detail="Database error during deletion")
        
        logger.info(f"Document {document_id} marked as deleted by user {user_id}")
        
        # Map document_name to name for DocumentResponse
        try:
            doc_data = deleted_doc.model_dump()
            if 'document_name' in doc_data and 'name' not in doc_data:
                doc_data['name'] = doc_data['document_name']
            logger.info("Response created successfully")
            return DocumentResponse(**doc_data)
        except Exception as response_error:
            logger.error(f"Error creating response: {response_error}")
            raise HTTPException(status_code=500, detail="Error creating response")
            
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.exception(f"Unexpected error deleting document {document_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error during deletion")


@router.delete("/{document_id}/hard-delete", response_model=DocumentResponse)
def hard_delete_document(
    document_id: str,
    authorization: str = Depends(get_authorization_token)
):
    """Hard delete a document - permanently remove it from the database"""
    try:
        logger.info(f"Hard deleting document: {document_id}")
        
        # Validate document_id
        if not document_id or not document_id.strip():
            logger.warning("Invalid document_id provided")
            raise HTTPException(status_code=400, detail="Invalid document ID")
        
        # Authorize user
        try:
            auth_res = auth_service.authorize(authorization)
            user_id = getattr(auth_res.session.user, "user_id", None) if auth_res.session and getattr(auth_res.session, "user", None) else None
            if not user_id:
                logger.warning("Unauthorized access attempt")
                raise HTTPException(status_code=401, detail="Unauthorized")
        except Exception as auth_error:
            logger.error(f"Authorization error: {auth_error}")
            raise HTTPException(status_code=401, detail="Invalid authorization token")

        # Perform hard delete
        try:
            deleted_doc = document_repo.hard_delete_document(document_id, user_id)
            if not deleted_doc:
                logger.warning(f"Document not found: {document_id}")
                raise HTTPException(status_code=404, detail="Document not found")
        except HTTPException:
            # Re-raise HTTP exceptions (like 404) as-is
            raise
        except Exception as delete_error:
            logger.error(f"Database error during hard deletion: {delete_error}")
            raise HTTPException(status_code=500, detail="Database error during hard deletion")
        
        logger.info(f"Document {document_id} permanently deleted by user {user_id}")
        
        # Map document_name to name for DocumentResponse
        try:
            doc_data = deleted_doc.model_dump()
            if 'document_name' in doc_data and 'name' not in doc_data:
                doc_data['name'] = doc_data['document_name']
            return DocumentResponse(**doc_data)
        except Exception as response_error:
            logger.error(f"Error creating response: {response_error}")
            raise HTTPException(status_code=500, detail="Error creating response")
            
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.exception(f"Unexpected error hard deleting document {document_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error during hard deletion")


@router.post("/list", response_model=GetFileListResponse, operation_id="get_file_list_unique")


def get_file_list(req: GetFileListRequest, authorization: str = Depends(get_authorization_token)):
    try:
        logger.info("Fetching file list")
        auth_res = auth_service.authorize(authorization)
        user_id = getattr(auth_res.session.user, "user_id", None) if auth_res.session and auth_res.session.user else None

        if auth_res.error or not user_id:
            logger.warning("Unauthorized or invalid session")
            raise HTTPException(status_code=401, detail="Invalid or expired token")

        docs = document_service.list_documents(user_id, req.business_id)
        logger.info(f"{len(docs)} documents fetched")
        return GetFileListResponse(documents=docs)
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(" Failed to fetch file list")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/list", response_model=GetFileListResponse)
def get_file_list_get(
    business_id: Optional[str] = None,
    authorization: str = Depends(get_authorization_token)
):
    try:
        logger.info("Fetching file list (GET)")
        auth_res = auth_service.authorize(authorization)
        user_id = getattr(auth_res.session.user, "user_id", None) if auth_res.session and auth_res.session.user else None

        if auth_res.error or not user_id:
            logger.warning("Unauthorized or invalid session")
            raise HTTPException(status_code=401, detail="Invalid or expired token")

        docs = document_service.list_documents(user_id, business_id)
        logger.info(f"{len(docs)} documents fetched")
        return GetFileListResponse(documents=docs)
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Failed to fetch file list (GET)")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get(
    "/folders/{folder_id}/files",
    response_model=TypingList[DocumentResponse],  # Use valid Pydantic response model
    operation_id="list_files_in_folder_unique"
)
def list_files_in_folder(folder_id: str, authorization: str = Depends(get_authorization_token)):
    try:
        logger.info(f"Listing files in folder: {folder_id}")
        auth_res = auth_service.authorize(authorization)
        user_id = getattr(auth_res.session.user, "user_id", None) if auth_res.session and getattr(auth_res.session, "user", None) else None

        if not user_id:
            logger.warning(" Unauthorized user")
            raise HTTPException(status_code=401, detail="Unauthorized")

        try:
            folder_uuid = UUID(folder_id)
        except Exception:
            logger.warning("Invalid folder UUID format")
            raise HTTPException(status_code=400, detail="Invalid folder_id format")

        docs = document_repo.list_documents(user_id=user_id)
        folder_docs = [doc for doc in docs if doc.folder_id == folder_uuid]
        logger.info(f"Found {len(folder_docs)} documents in folder")

        # Map document_name to name if needed for DocumentResponse
        responses = []
        for doc in folder_docs:
            doc_data = doc.model_dump()
            if 'document_name' in doc_data and 'name' not in doc_data:
                doc_data['name'] = doc_data['document_name']
            responses.append(DocumentResponse(**doc_data))
        return responses

    except Exception as e:
        logger.exception("Error in list_files_in_folder")
        raise HTTPException(status_code=500, detail="Internal Server Error")



@router.put("/{document_id}/authors-keywords-supervisors", response_model=DocumentResponse)
def update_authors_keywords_supervisors(
    document_id: str,
    update_req: DocumentEditRequest,
    authorization: str = Depends(get_authorization_token)
):
    try:
        logger.info(f"Updating authors, keywords, and supervisors for document: {document_id}")
        auth_res = auth_service.authorize(authorization)
        user_id = getattr(auth_res.session.user, "user_id", None) if auth_res.session and getattr(auth_res.session, "user", None) else None
        if not user_id:
            raise HTTPException(status_code=401, detail="Unauthorized")

        # Fetch document
        doc = document_repo.get_document_by_id(document_id)
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")

        # Fetch metadata record
        meta_record = document_repo.get_document_metadata_by_document_id(document_id)
        if not meta_record:
            raise HTTPException(status_code=404, detail="Document metadata not found")

        # Get current metadata - meta_record is already a dict
        meta_data = meta_record or {}
        
        # Update only authors, keywords, and supervisors if provided
        if update_req.authors is not None:
            meta_data['authors'] = update_req.authors
            logger.debug(f"Updated authors to: {update_req.authors}")
        
        if update_req.keywords is not None:
            meta_data['keywords'] = update_req.keywords
            logger.debug(f"Updated keywords to: {update_req.keywords}")
            
        if update_req.supervisor is not None:
            meta_data['supervisor'] = update_req.supervisor
            logger.debug(f"Updated supervisors to: {update_req.supervisor}")
        
        # Always update the timestamp (removed timestamp fields from metadata)
        now = datetime.now(timezone.utc)
        
        logger.debug(f"Final metadata to save: {meta_data}")

        # Save updated metadata
        document_repo.update_document_metadata(document_id, meta_data)

        # Also update the main document table's meta_data column
        doc.meta_data = meta_data
        doc.updated_at = now
        document_repo.update_document(doc)

        # Return updated document by fetching fresh data
        updated_doc = document_repo.get_document_by_id(document_id)
        if not updated_doc:
            raise HTTPException(status_code=404, detail="Document not found after update")
            
        doc_data = updated_doc.model_dump()
        if 'document_name' in doc_data and 'name' not in doc_data:
            doc_data['name'] = doc_data['document_name']
        return DocumentResponse(**doc_data)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Error updating authors, keywords, and supervisors")
        raise HTTPException(status_code=500, detail="Failed to update authors, keywords, and supervisors")



