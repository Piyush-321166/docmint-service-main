# from docmintservice.utils.settings import get_db
# from model.document_report import DocumentContents
# from docmintservice.domain.api import ApiResponse
# from docmintservice.utils.json_to_pdf import json_to_pdf
# from docmintservice.utils.loggerutil import TreeLogger

# logger = TreeLogger(__name__)

# class ProcessFileRepo:
#     def __init__(self, db: get_db):
#         self.db = db

#     async def process_file_repo(self, id: str):
#         try:
#             response = self.db.query(DocumentContents).filter(DocumentContents.doc_id == id).first()
#             json_data =  response.json_content
#             pdf_name = response.doc_id
#             url = json_to_pdf(json_data, pdf_name)
#             return ApiResponse(error=False, success=True, msg="json to pdf file created successfully", result=url)
#         except Exception as e:
#             raise e
