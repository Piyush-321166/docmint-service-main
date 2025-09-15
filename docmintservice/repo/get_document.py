# # # from sqlalchemy import select
# # # from docmintservice.utils.settings import get_db
# # # from docmintservice.model.document_record import DocumentInfos
# # # from docmintservice.api.controller.get_document import ApiResponse
# # # from docmintservice.domain.document import DocumentInfo
# # # from docmintservice.utils.loggerutil import TreeLogger


# # # logger = TreeLogger(__name__)


# # # class GetDocumentRepo:
# # #     def __init__(self, db: get_db):
# # #         self.db = db


# # #     async def get_document(self, doc_id: str):
# # #         try:
# # #             response = (await self.db.scalars(select(DocumentInfos).where(DocumentInfos.id == doc_id))).first()
# # #             document = DocumentInfo(Id=response.id, NoOfPages=response.no_of_pages, Title=response.title, Author=response.author, Subject=response.subject, Format = response.format , Keywords=response.keywords, Trapped = response.trapped, Creator=response.creator, Producer=response.producer, CreationDate=response.creation_date, ModDate=response.mod_date, Size=response.size, Name=response.name, FileUrl=response.file_url)
# # #             return ApiResponse(error=False, success=True, msg="document found", result=document)
# # #         except Exception as e:
# # #             logger.error(f"Error retrieving document with ID {doc_id}: {e}")
# # #             raise e
        
# # #     async def get_all_documents(self):
# # #         try:
# # #             response = (await self.db.scalars(select(DocumentInfos))).all()
# # #             documents = []
# # #             for document in response:
# # #                 documents.append(DocumentInfo(Id=document.id, NoOfPages=document.no_of_pages, Title=document.title, Author=document.author, Subject=document.subject, Format = document.format , Keywords=document.keywords, Trapped = document.trapped, Creator=document.creator, Producer=document.producer, CreationDate=document.creation_date, ModDate=document.mod_date, Size=document.size, Name=document.name, FileUrl=document.file_url))
# # #             return ApiResponse(error=False, success=True, msg="documents found", result=documents)
# # #         except Exception as e:
# # #             logger.error(f"Error retrieving all documents: {e}")
# # #             raise e






# from sqlalchemy import select
# from docmintservice.utils.settings import get_db
# from model.document_report import DocumentInfos
# from docmintservice.domain.document import DocumentInfo
# from docmintservice.utils.loggerutil import TreeLogger

# logger = TreeLogger(__name__)

# class GetDocumentRepo:
#     def __init__(self, db: get_db):
#         self.db = db

#     async def get_document(self, doc_id: str):
#         from docmintservice.api.controller.get_document import ApiResponse  # Moved inside the method
#         try:
#             response = (await self.db.scalars(select(DocumentInfos).where(DocumentInfos.id == doc_id))).first()
#             if response is None:
#                 return ApiResponse(error=True, success=False, msg="Document not found", result=None)

#             document = DocumentInfo(
#                 Id=response.id, NoOfPages=response.no_of_pages, Title=response.title,
#                 Author=response.author, Subject=response.subject, Format=response.format,
#                 Keywords=response.keywords, Trapped=response.trapped, Creator=response.creator,
#                 Producer=response.producer, CreationDate=response.creation_date, ModDate=response.mod_date,
#                 Size=response.size, Name=response.name, FileUrl=response.file_url
#             )
#             return ApiResponse(error=False, success=True, msg="Document found", result=document)
#         except Exception as e:
#             logger.error(f"Error retrieving document with ID {doc_id}: {e}")
#             raise e

#     async def get_all_documents(self):
#         from docmintservice.api.controller.get_document import ApiResponse  # Moved inside the method
#         try:
#             response = (await self.db.scalars(select(DocumentInfos))).all()
#             documents = [
#                 DocumentInfo(
#                     Id=document.id, NoOfPages=document.no_of_pages, Title=document.title,
#                     Author=document.author, Subject=document.subject, Format=document.format,
#                     Keywords=document.keywords, Trapped=document.trapped, Creator=document.creator,
#                     Producer=document.producer, CreationDate=document.creation_date, ModDate=document.mod_date,
#                     Size=document.size, Name=document.name, FileUrl=document.file_url
#                 )
#                 for document in response
#             ]
#             return ApiResponse(error=False, success=True, msg="Documents found", result=documents)
#         except Exception as e:
#             logger.error(f"Error retrieving all documents: {e}")
#             raise e
