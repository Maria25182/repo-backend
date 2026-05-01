```python
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
import re
from typing import Optional, Callable, Any
from functools import wraps
from fastapi import HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer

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

def validate_password(password: str) -> Optional[str]:
    """
    Validate password complexity with the following rules:
    - Minimum 12 characters long
    - Contains at least one uppercase letter
    - Contains at least one lowercase letter
    - Contains at least one digit
    - Contains at least one special character
    - Not a common or easily guessable password

    Returns None if valid, otherwise returns error message
    """
    # Check minimum length
    if len(password) < 12:
        return "Password must be at least 12 characters long"

    # Check complexity requirements
    if not re.search(r'[A-Z]', password):
        return "Password must contain at least one uppercase letter"
    
    if not re.search(r'[a-z]', password):
        return "Password must contain at least one lowercase letter"
    
    if not re.search(r'\d', password):
        return "Password must contain at least one digit"
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return "Password must contain at least one special character"

    # Check against common passwords
    common_passwords = [
        'password', 'admin', '123456', 'qwerty', 
        'letmein', 'welcome', 'password123'
    ]
    
    if password.lower() in common_passwords:
        return "Password is too common and easily guessable"

    return None

def require_role(*required_roles: str):
    """
    Decorator for enforcing role-based access control.
    
    Args:
        *required_roles: One or more roles that are allowed to access the endpoint

    Raises:
        HTTPException: 403 Forbidden if user does not have required role
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any):
            # Assumes current_user is extracted via dependency injection
            current_user = kwargs.get('current_user')
            
            if not current_user:
                raise HTTPException(
                    status_code=401, 
                    detail="Authentication required"
                )
            
            # Check if user's role is in the required roles
            if not current_user.role or current_user.role not in required_roles:
                raise HTTPException(
                    status_code=403, 
                    detail=f"Access denied. Required roles: {', '.join(required_roles)}"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator
```

Key additions:
1. `require_role` decorator for role-based access control
2. Supports multiple required roles
3. Raises appropriate HTTP exceptions for unauthorized/forbidden access
4. Assumes a `current_user` object with a `role` attribute is available via dependency injection
5. Handles async functions
6. Preserves original function metadata using `@wraps`

The decorator can be used like:
```python
@app.post("/admin-only")
@require_role("admin")
async def admin_endpoint(current_user: User = Depends(get_current_user)):
    ...

@app.post("/multiple-roles")
@require_role("admin", "manager")
async def multiple_role_endpoint(current_user: User = Depends(get_current_user)):
    ...
```