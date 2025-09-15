

# from docmintservice.repo.get_document import GetDocumentRepo
# from docmintservice.utils.loggerutil import TreeLogger


# logger = TreeLogger(__name__)

# class GetDocumentService:
#     def __init__(self, doc_repo: GetDocumentRepo):
#         self.logger = TreeLogger(__name__)
#         self.doc_repo = doc_repo

#     async def get_document_service(self, id: str):
#         try:
#             return await self.doc_repo.get_document(id)
#         except Exception as e:
#             logger.error(f"Error retrieving document with ID {id}: {e}")
#             raise e
        
#     async def get_all_documents_service(self):
#         try:
#             return await self.doc_repo.get_all_documents()
#         except Exception as e:
#             logger.error(f"Error retrieving documents: {e}")
#             raise e