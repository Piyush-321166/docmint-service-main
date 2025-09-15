from docmintservice.model.user_record import UserRecord
from passlib.context import CryptContext
from typing import Dict

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    Hash the user's password.

    Args:
        password: The raw password string.

    Returns:
        str: The hashed password.
    """
    return pwd_context.hash(password)


def map_user_create_to_user_record(data: Dict[str, str], password: str, is_business: bool = False) -> UserRecord:
    hashed_password = hash_password(password)
    return UserRecord(
        email=data["email"],
        username=data["username"],
        full_name=data["full_name"],
        phone=data.get("phone", ""),
        profile_pic_url=data.get("profile_pic_url", ""),
        password=hashed_password,
        role="business" if is_business else "user"
    )


class UserMapper:
    pass


user_mapper = UserMapper()