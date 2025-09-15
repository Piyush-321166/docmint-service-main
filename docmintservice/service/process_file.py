# from docmintservice.repo.process_file import ProcessFileRepo
# from docmintservice.utils.loggerutil import TreeLogger

# logger = TreeLogger(__name__)


# class ProcessFileService:
#     def __init__(self, item_repo: ProcessFileRepo):
#         self.item_repo = item_repo
        
#     async def process_file_service(self, id: str):
#         try:
#             return await self.item_repo.process_file_repo(id)
#         except Exception as e:
#             raise e
