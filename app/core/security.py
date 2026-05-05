from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
import re
from typing import Optional

from .config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def validate_password_complexity(password: str) -> Optional[str]:
    """
    Validate password complexity based on multiple security criteria
    
    Args:
        password (str): Password to validate
    
    Returns:
        Optional[str]: Error message if validation fails, None if valid
    """
    # Check minimum length
    if len(password) < 10:
        return "Password must be at least 10 characters long"
    
    # Check for at least one uppercase letter
    if not re.search(r'[A-Z]', password):
        return "Password must contain at least one uppercase letter"
    
    # Check for at least one lowercase letter
    if not re.search(r'[a-z]', password):
        return "Password must contain at least one lowercase letter"
    
    # Check for at least one digit
    if not re.search(r'\d', password):
        return "Password must contain at least one number"
    
    # Check for at least one special character
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return "Password must contain at least one special character"
    
    # Check against common weak passwords
    weak_passwords = [
        'password', 'qwerty', '123456', 'admin', 
        'welcome', 'letmein', '12345678'
    ]
    if password.lower() in weak_passwords:
        return "Password is too common and not allowed"
    
    return None