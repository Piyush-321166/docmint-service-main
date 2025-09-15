from docmintservice.domain import ErrorCode
from docmintservice.domain.business import Business
from docmintservice.domain.business_req_res import (
    CreateBusinessRequest, CreateBusinessResponse,
    GetBusinessRequest, GetBusinessResponse,
    ListBusinessRequest, ListBusinessResponse
)
from docmintservice.mapper.business_mapper import to_response, map_business_record_to_business, map_business_to_business_record
from docmintservice.repo.business_repo import BusinessRepo
from docmintservice.repo.user_repo import UserRepo
from docmintservice.service.auth_service import AuthService
from docmintservice.service.user_service import UserService
from docmintservice.utils import loggerutil, uuidutil
from docmintservice.domain.user_req_res import CreateUserRequest
from docmintservice.domain.user import User
from docmintservice.model.user_record import UserRecord
from docmintservice.utils.hashing import Hash
from docmintservice.utils.strutil import generate_username_from_name, generate_unique_username
from docmintservice.minio_client import MinioClient
import os
import base64

class BusinessService:
    def __init__(self, auth_service: AuthService, business_repo: BusinessRepo, user_repo: UserRepo, user_service: UserService):
        self.auth_service = auth_service
        self.business_repo = business_repo
        self.user_repo = user_repo
        self.user_service = user_service
        self.minio_client = MinioClient()
        self.logger = loggerutil.get_logger(self.__class__.__name__)

    def create_business(self, req: CreateBusinessRequest) -> CreateBusinessResponse:
        try:
            if not req.password:
                return CreateBusinessResponse(error=True, msg="Password is required")
            
            profile_pic_url = req.profile_pic_url
            
            if req.profile_pic_url and req.profile_pic_url.startswith('data:image'):
                try:
                    header, encoded = req.profile_pic_url.split(',', 1)
                    file_ext = header.split('/')[1].split(';')[0]
                    file_data = base64.b64decode(encoded)
                    filename = f"business_profile_{uuidutil.get_uuid()}.{file_ext}"
                    temp_path = f"/tmp/{filename}"
                    with open(temp_path, 'wb') as f:
                        f.write(file_data)
                    profile_pic_url = self.minio_client.upload_file(temp_path, f"business_profiles/{filename}")
                    os.remove(temp_path)
                except Exception as e:
                    self.logger.error(f"Failed to upload business profile picture: {e}")
                    return CreateBusinessResponse(error=True, msg="Failed to upload profile picture")
            elif req.profile_pic_url and req.profile_pic_url.startswith('http'):
                # Already a URL, do nothing
                pass
            else:
                # If not a valid URL or base64, clear the field
                profile_pic_url = None
            
            with self.business_repo.db.get_session() as session:
                existing_user = self.user_repo.get_user_by_email(req.email)
                if existing_user:
                    return CreateBusinessResponse(error=True, msg="Business email already exists")
                
                base_username = generate_username_from_name(req.name)
                existing_usernames = self.user_repo.get_existing_usernames()
                unique_username = generate_unique_username(base_username, existing_usernames)
                
                business_user = User(
                    full_name=req.name,
                    email=req.email,
                    phone=req.phone,
                    profile_pic_url=profile_pic_url,
                    username=unique_username,
                    role="business"
                )
                
                user_record = UserRecord(
                    user_id=uuidutil.get_uuid(),
                    username=unique_username,
                    full_name=business_user.full_name,
                    email=business_user.email,
                    phone=business_user.phone,
                    password=Hash.hash(req.password),
                    profile_pic_url=business_user.profile_pic_url,
                    role="business"
                )
                
                session.add(user_record)
                session.flush()
                
                business = Business(
                    business_id=str(user_record.user_id),
                    name=req.name,
                    email=req.email,
                    phone=req.phone,
                    industry_type=req.industry_type,
                    address=req.address,
                    profile_pic_url=profile_pic_url
                )
                
                business_record = map_business_to_business_record(business)
                session.add(business_record)
                session.commit()
                session.refresh(business_record)
                
                created_business = map_business_record_to_business(business_record)

            return CreateBusinessResponse(error=False, business=created_business)
        except Exception as e:
            self.logger.exception("Error creating business: %s", str(e))
            return CreateBusinessResponse(error=True, msg="Failed to create business")

    def get_business_by_id(self, req: GetBusinessRequest) -> GetBusinessResponse:
        auth_res = self.auth_service.authorize(req.authorization)
        if auth_res.error:
            return GetBusinessResponse(error=True, code=ErrorCode.UNAUTHORIZED, msg="Invalid or expired token")

        business = self.business_repo.get_business_by_id(req.business_id)
        if not business:
            return GetBusinessResponse(error=True, code=ErrorCode.NOT_FOUND, msg="Business not found")

        response_model = to_response(business)
        return GetBusinessResponse(error=False, business=response_model)

    def list_businesses(self, req: ListBusinessRequest) -> ListBusinessResponse:
        auth_res = self.auth_service.authorize(req.authorization)
        if auth_res.error:
            return ListBusinessResponse(error=True, code=ErrorCode.UNAUTHORIZED, msg="Invalid or expired token")

        businesses = self.business_repo.list_businesses()
        if not businesses:
            return ListBusinessResponse(error=True, code=ErrorCode.NOT_FOUND, msg="No businesses found")

        response_models = [to_response(b) for b in businesses]
        return ListBusinessResponse(error=False, businesses=response_models)
        