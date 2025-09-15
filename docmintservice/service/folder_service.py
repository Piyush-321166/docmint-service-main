
from typing import Optional, List
from docmintservice.domain.folder import Folder
from docmintservice.repo.folder_repo import FolderRepo

class FolderService:
    def __init__(self, repo: FolderRepo):
        self.repo = repo

    def create_folder(self, folder: Folder) -> Folder:
        return self.repo.create_folder(folder)

    def get_folder(self, folder_id: str) -> Optional[Folder]:
        return self.repo.get_folder_by_id(folder_id)

    def list_folders(self, user_id: str, parent_id: Optional[str] = None) -> List[Folder]:
        return self.repo.list_folders(user_id, parent_id)

    def delete_folder(self, folder_id: str) -> None:
        self.repo.delete_folder(folder_id)