from typing import List, Optional
from docmintservice.domain.user import User
from docmintservice.model.user_record import UserRecord
from docmintservice.repo.datasource import DataSource, Repo
from docmintservice.utils import uuidutil
from docmintservice.utils.hashing import Hash
from docmintservice.utils.strutil import generate_username_from_name, generate_unique_username


def _map_user_record_to_user(user_record: UserRecord) -> User:
    return User(
        user_id=str(user_record.user_id),
        email=str(user_record.email),
        username=str(user_record.username),
        full_name=str(user_record.full_name),
        phone=str(user_record.phone) if user_record.phone else None,
        profile_pic_url=str(user_record.profile_pic_url) if user_record.profile_pic_url else None,
        role=str(user_record.role) if user_record.role else None
    )


class UserRepo(Repo):
    def __init__(self, db: DataSource):
        super().__init__(db)

    def list_users(self, skip: int = 0, limit: int = 10) -> List[User]:
        """List users with pagination support."""
        with self.db.get_session() as session:
            user_records = (
                session.query(UserRecord)
                .offset(skip)
                .limit(limit)
                .all()
            )
            return [_map_user_record_to_user(user_record) for user_record in user_records]

    def get_user_by_id(self, user_id: str) -> Optional[User]:
        with self.db.get_session() as session:
            user_record = (
                session.query(UserRecord)
                .filter(UserRecord.user_id == user_id)
                .first()
            )
            if user_record:
                return _map_user_record_to_user(user_record)
        return None

    def get_user_by_email(self, email: str) -> Optional[UserRecord]:
        with self.db.get_session() as session:
            return (
                session.query(UserRecord)
                .filter(UserRecord.email == email)
                .first()
            )

    def get_existing_usernames(self) -> List[str]:
        """Get all existing usernames for uniqueness checking."""
        with self.db.get_session() as session:
            usernames = session.query(UserRecord.username).all()
            return [str(username[0]) for username in usernames if username[0]]

    def create_user(self, user_data: User, password: str, is_business: bool = False) -> User:
        with self.db.get_session() as session:
            # Generate username from full name
            base_username = generate_username_from_name(user_data.full_name)
            
            # Get existing usernames and ensure uniqueness
            existing_usernames = self.get_existing_usernames()
            unique_username = generate_unique_username(base_username, existing_usernames)
            
            user_record = UserRecord(
                user_id=uuidutil.get_uuid(),
                username=unique_username,
                full_name=user_data.full_name,
                email=user_data.email,
                phone=user_data.phone,
                password=password,
                profile_pic_url=user_data.profile_pic_url,
                role="business" if is_business else "user"
            )
            session.add(user_record)
            session.commit()
            return _map_user_record_to_user(user_record)

    def update_user(self, user_id: str, user_data: User) -> Optional[User]:
        with self.db.get_session() as session:
            user_record = (
                session.query(UserRecord)
                .filter(UserRecord.user_id == user_id)
                .first()
            )
            if not user_record:
                return None

            # Only update fields that are provided and not None
            if user_data.username is not None:
                user_record.username = user_data.username
            if user_data.full_name is not None:
                user_record.full_name = user_data.full_name
            if user_data.email is not None:
                user_record.email = user_data.email
            if user_data.phone is not None:
                user_record.phone = user_data.phone
            if user_data.profile_pic_url is not None:
                user_record.profile_pic_url = user_data.profile_pic_url

            session.commit()
            session.refresh(user_record)
            return _map_user_record_to_user(user_record)

    def delete_user(self, user_id: str) -> bool:
        with self.db.get_session() as session:
            user_record = (
                session.query(UserRecord)
                .filter(UserRecord.user_id == user_id)
                .first()
            )
            if user_record:
                session.delete(user_record)
                session.commit()
                return True
        return False

    def get_user_record_by_id(self, user_id: str) -> Optional[UserRecord]:
        with self.db.get_session() as session:
            return (
                session.query(UserRecord)
                .filter(UserRecord.user_id == user_id)
                .first()
            )

    def update_user_password(self, user_id: str, hashed_password: str) -> bool:
        with self.db.get_session() as session:
            user_record = (
                session.query(UserRecord)
                .filter(UserRecord.user_id == user_id)
                .first()
            )
            if not user_record:
                return False
            user_record.password = hashed_password
            session.commit()
            return True