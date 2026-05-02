from datetime import datetime, timedelta
from enum import Enum, auto
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from .config import settings

class UserRole(Enum):
    ADMIN = "admin"
    USER = "user"
    MANAGER = "manager"

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def create_access_token(data: dict, role: Optional[UserRole] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({
        "exp": expire,
        "role": role.value if role else None
    })
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def decode_access_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return {}

def get_user_role_from_token(token: str) -> Optional[UserRole]:
    payload = decode_access_token(token)
    role_str = payload.get("role")
    return UserRole(role_str) if role_str else None