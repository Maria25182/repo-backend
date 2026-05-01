```python
from datetime import datetime, timedelta
import logging
from typing import Dict, Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from .config import settings

# Configure logging for password complexity events
password_complexity_logger = logging.getLogger('password_complexity')

pwd_context = CryptContext(
    schemes=["bcrypt"], 
    deprecated="auto", 
    bcrypt__default_rounds=14,  # Increased work factor for enhanced security
    bcrypt__max_rounds=16,      # Upper limit to prevent excessive computation
    bcrypt__min_rounds=12,      # Minimum acceptable rounds
    bcrypt__ident="2b"          # Use most secure bcrypt variant
)

def log_password_complexity(event_type: str, details: Dict[str, str]) -> None:
    """
    Log password complexity events securely without storing actual passwords.
    
    Args:
        event_type (str): Type of password complexity event
        details (Dict[str, str]): Additional event metadata
    """
    log_entry = {
        'event_type': event_type,
        'timestamp': datetime.utcnow().isoformat(),
        **details
    }
    password_complexity_logger.info(log_entry)

def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt with secure defaults.
    
    Args:
        password (str): Plain text password to hash
    
    Returns:
        str: Bcrypt hashed password
    """
    complexity_details = {
        'length': len(password),
        'has_uppercase': any(c.isupper() for c in password),
        'has_lowercase': any(c.islower() for c in password),
        'has_digit': any(c.isdigit() for c in password),
        'has_special_char': any(not c.isalnum() for c in password)
    }
    
    log_password_complexity('password_hashed', complexity_details)
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    """
    Verify a plain text password against its hashed version.
    
    Args:
        plain (str): Plain text password 
        hashed (str): Hashed password to compare against
    
    Returns:
        bool: True if password matches, False otherwise
    """
    is_valid = pwd_context.verify(plain, hashed)
    
    log_password_complexity('password_verification', {
        'result': 'success' if is_valid else 'failure'
    })
    
    return is_valid

def create_access_token(data: dict) -> str:
    """
    Create a JWT access token with expiration.
    
    Args:
        data (dict): Payload data for the token
    
    Returns:
        str: Encoded JWT token
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
```