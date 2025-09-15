from docmintservice.model.document_record import Document as DocumentRecord
from docmintservice.domain.document import Document

def orm_to_domain(orm_obj: DocumentRecord) -> Document:
    return Document(
        document_id=orm_obj.document_id,
        document_name=orm_obj.document_name,
        document_url=orm_obj.document_url,
        user_id=orm_obj.user_id,
        business_id=orm_obj.business_id,
        meta_data=orm_obj.meta_data,
        created_at=orm_obj.created_at,
        updated_at=orm_obj.updated_at,
    )

def domain_to_orm(domain_obj: Document) -> DocumentRecord:
    return DocumentRecord(
        document_id=domain_obj.document_id,
        document_name=domain_obj.document_name,
        document_url=domain_obj.document_url,
        user_id=domain_obj.user_id,
        business_id=domain_obj.business_id,
        meta_data=domain_obj.meta_data,
    )