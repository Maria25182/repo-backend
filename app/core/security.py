```python
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from typing import Optional
import re

from .config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    validate_password_complexity(password)
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    validate_password_complexity(plain)
    return pwd_context.verify(plain, hashed)

def validate_password_complexity(password: str) -> None:
    """
    Validate password complexity with the following rules:
    - Minimum length of 8 characters
    - Contains at least 1 uppercase letter
    - Contains at least 1 lowercase letter
    - Contains at least 1 number
    - Contains at least 1 special character
    """
    if not password:
        raise ValueError("Password cannot be empty")
    
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters long")
    
    if not re.search(r'[A-Z]', password):
        raise ValueError("Password must contain at least 1 uppercase letter")
    
    if not re.search(r'[a-z]', password):
        raise ValueError("Password must contain at least 1 lowercase letter")
    
    if not re.search(r'\d', password):
        raise ValueError("Password must contain at least 1 number")
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        raise ValueError("Password must contain at least 1 special character")

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
```