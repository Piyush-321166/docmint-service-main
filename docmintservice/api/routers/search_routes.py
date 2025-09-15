from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from docmintservice.repo.datasource import get_db, DataSource
from docmintservice.repo.document_repo import DocumentRepo
from docmintservice.service.auth_service import require_user
from docmintservice.domain.search_req_res import SearchResponse, SearchRequest
from docmintservice.service.search_service import SearchService

router = APIRouter(prefix="/search", tags=["Search"])
db = DataSource().get_session()  # or however you get a SQLAlchemy session
document_repo = DocumentRepo(DataSource())  # or db if DocumentRepo takes session directly
service = SearchService(document_repo, db)

from fastapi import HTTPException
from fastapi.middleware.cors import CORSMiddleware

@router.get("/", response_model=SearchResponse)
def search_endpoint(
    query: str = Query(..., description="Search text"),
    user_id: str = Query(None, description="User ID for the search"),
    limit: int = Query(10, description="Max number of results"),
    meta_field: str = Query(None, description="Metadata field to search (e.g. authors, supervisor, keywords)"),
    user=Depends(require_user)
):
    try:
        req = SearchRequest(query=query, limit=limit, user_id=user_id, meta_field=meta_field)
        return service.search(req)
    except Exception as e:
        print(f"[Error] Search failed: {e}")
        raise HTTPException(status_code=500, detail="Search operation failed.")
