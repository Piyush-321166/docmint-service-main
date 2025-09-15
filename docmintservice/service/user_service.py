from docmintservice.domain import ErrorCode
from docmintservice.domain.user_req_res import (
    CreateUserRequest, CreateUserResponse,
    ListUserRequest, ListUserResponse,
    GetUserRequest, GetUserResponse,
    UpdateUserRequest, UpdateUserResponse, UpdateUserPasswordRequest, UpdateUserPasswordResponse
)
from docmintservice.repo.user_repo import UserRepo
from docmintservice.service.auth_service import AuthService
from docmintservice.utils import loggerutil
from docmintservice.utils import uuidutil
from docmintservice.utils.hashing import Hash
from docmintservice.utils.strutil import is_empty
from docmintservice.minio_client import MinioClient
from docmintservice.domain.user import User
from docmintservice.domain.business import Business
from docmintservice.repo.business_repo import BusinessRepo
import os
import base64


class UserService:
    def __init__(self, auth_service: AuthService, user_repo: UserRepo, minio_client: MinioClient,business_repo: BusinessRepo):
        self.auth_service = auth_service
        self.user_repo = user_repo
        self.minio_client = minio_client
        self.business_repo = business_repo
        self.logger = loggerutil.get_logger(self.__class__.__name__)

    def create_user(self, req: CreateUserRequest, is_business: bool = False) -> CreateUserResponse:
        """Create a new user or business."""
        self.logger.debug("Creating new user or business")

        if not req.user:
            return CreateUserResponse(error=True, msg="User data is required")
        if not req.password:
            return CreateUserResponse(error=True, msg="Password is required")
        if is_empty(req.user.email):
            return CreateUserResponse(error=True, msg="Email is required")
        if is_empty(req.user.full_name):
            return CreateUserResponse(error=True, msg="Full name is required")
        if is_business and is_empty(req.user.profile_pic_url):
            return CreateUserResponse(error=True, msg="Profile picture URL is required for business users")

        existing_user = self.user_repo.get_user_by_email(req.user.email)
        if existing_user:
            return CreateUserResponse(error=True, msg="User already exists")

        # Always ensure only a MinIO URL is saved
        if req.user.profile_pic_url and req.user.profile_pic_url.startswith('data:image'):
            try:
                header, encoded = req.user.profile_pic_url.split(',', 1)
                file_ext = header.split('/')[1].split(';')[0]
                file_data = base64.b64decode(encoded)
                filename = f"user_profile_{uuidutil.get_uuid()}.{file_ext}"
                temp_path = f"/tmp/{filename}"
                with open(temp_path, 'wb') as f:
                    f.write(file_data)
                minio_url = self.minio_client.upload_file(temp_path, f"user_profiles/{filename}")
                os.remove(temp_path)
                req.user.profile_pic_url = minio_url
            except Exception as e:
                self.logger.error(f"Failed to upload profile picture: {e}")
                return CreateUserResponse(error=True, msg="Failed to upload profile picture")
        elif req.user.profile_pic_url and req.user.profile_pic_url.startswith('http'):
            # Already a URL, do nothing
            pass
        else:
            # If not a valid URL or base64, clear the field
            req.user.profile_pic_url = None

        hashed_password = Hash.hash(req.password)
        created_user = self.user_repo.create_user(req.user, hashed_password, is_business)

        return CreateUserResponse(error=False, user=created_user)

    def list_users(self, req: ListUserRequest, authorization: str) -> ListUserResponse:
        """List all users with pagination."""
        auth_res = self.auth_service.authorize(authorization)
        if not auth_res:
            return ListUserResponse(error=True, code=ErrorCode.INTERNAL_ERROR, msg="Unauthorized")

        users = self.user_repo.list_users(skip=req.skip or 0, limit=req.limit or 10)
        if not users:
            return ListUserResponse(error=True, code=ErrorCode.NOT_FOUND, msg="No users found")

        self.logger.debug(f"Users found: {users}")
        return ListUserResponse(error=False, users=users)

    def get_user_by_id(self, req: GetUserRequest) -> GetUserResponse:
        """Get a user by ID after authorization."""
        user_record = self.user_repo.get_user_by_id(req.user_id)
        if not user_record:
            return GetUserResponse(error=True, code=ErrorCode.NOT_FOUND, msg="User not found")

        self.logger.debug(f"User found: {user_record}")
        return GetUserResponse(error=False, user=user_record)

    def update_user(self, req: UpdateUserRequest, authorization: str) -> UpdateUserResponse:
        """Update user details (excluding password and user_id)."""
        auth_res = self.auth_service.authorize(authorization)
        if not auth_res:
            return UpdateUserResponse(error=True, msg="Unauthorized")

        user = self.user_repo.get_user_by_id(req.user_id)
        if not user:
            return UpdateUserResponse(error=True, msg="User not found")

        updated_user = self.user_repo.update_user(req.user_id, req.user)
        return UpdateUserResponse(error=False, user=updated_user)

    def update_user_password(self, req: UpdateUserPasswordRequest, authorization: str) -> UpdateUserPasswordResponse:
        auth_res = self.auth_service.authorize(authorization)
        if not auth_res:
            return UpdateUserPasswordResponse(success=False, msg="Unauthorized")

        if req.new_password != req.confirm_password:
            return UpdateUserPasswordResponse(success=False, msg="Passwords do not match")

        user_record = self.user_repo.get_user_record_by_id(req.user_id)
        if not user_record:
            return UpdateUserPasswordResponse(success=False, msg="User not found")

        password_hash = str(user_record.password) if user_record.password is not None else None
        if not password_hash or not Hash.verify(req.old_password, password_hash):
            return UpdateUserPasswordResponse(success=False, msg="Old password is incorrect")

        hashed_new_password = Hash.hash(req.new_password)
        self.user_repo.update_user_password(req.user_id, hashed_new_password)
        return UpdateUserPasswordResponse(success=True, msg="Password updated successfully")

    def upload_profile_picture(self, user_id: str, file_path: str, authorization: str) -> UpdateUserResponse:
        """Upload profile picture to MinIO and update user's profile_pic_url."""
        auth_res = self.auth_service.authorize(authorization)
        if not auth_res:
            return UpdateUserResponse(error=True, msg="Unauthorized")

        user = self.user_repo.get_user_by_id(user_id)
        if not user:
            return UpdateUserResponse(error=True, msg="User not found")

        if not os.path.exists(file_path):
            self.logger.error(f"File not found: {file_path}")
            return UpdateUserResponse(error=True, msg="File not found")

        object_name = f"profile_pictures/{user_id}_{os.path.basename(file_path)}"

        try:
            profile_pic_url = self.minio_client.upload_file(file_path, object_name)
        except Exception as e:
            self.logger.error(f"Failed to upload profile picture: {str(e)}")
            return UpdateUserResponse(error=True, msg="Failed to upload profile picture")

        updated_user = self.user_repo.update_user(user_id, User(
            email=user.email,
            full_name=user.full_name,
            profile_pic_url=profile_pic_url
        ))
        return UpdateUserResponse(error=False, user=updated_user)