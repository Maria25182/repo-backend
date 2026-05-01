```python
from sqlalchemy.orm import Session
from ..models.user import User
from ..schemas.user import UserCreate, UserUpdate
from ..core.security import hash_password
from ..core.exceptions import PasswordValidationError
import re

def validate_password(password: str):
    """
    Validate password length and complexity.
    
    Args:
        password (str): Password to validate
    
    Raises:
        PasswordValidationError: If password does not meet requirements
    """
    if not password:
        raise PasswordValidationError("Password cannot be empty")
    
    if len(password) < 8:
        raise PasswordValidationError("Password must be at least 8 characters long")
    
    if len(password) > 128:
        raise PasswordValidationError("Password cannot exceed 128 characters")
    
    # Check for at least one uppercase, one lowercase, one digit, and one special character
    if not re.search(r'[A-Z]', password):
        raise PasswordValidationError("Password must contain at least one uppercase letter")
    
    if not re.search(r'[a-z]', password):
        raise PasswordValidationError("Password must contain at least one lowercase letter")
    
    if not re.search(r'\d', password):
        raise PasswordValidationError("Password must contain at least one digit")
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        raise PasswordValidationError("Password must contain at least one special character")

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

def get_user_by_id(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()

def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(User).filter(User.is_active == True).offset(skip).limit(limit).all()

def create_user(db: Session, user_data: UserCreate):
    # Check if user with email already exists
    existing_user = get_user_by_email(db, user_data.email)
    if existing_user:
        raise ValueError("User with this email already exists")
    
    validate_password(user_data.password)
    user = User(name=user_data.name, email=user_data.email, hashed_password=hash_password(user_data.password))
    db.add(user); db.commit(); db.refresh(user)
    return user

def update_user(db: Session, user_id: int, user_data: UserUpdate):
    user = get_user_by_id(db, user_id)
    if not user:
        return None
    
    # Validate password if it's being updated
    if hasattr(user_data, 'password') and user_data.password:
        validate_password(user_data.password)
    
    for field, value in user_data.model_dump(exclude_unset=True).items():
        if field == 'password':
            value = hash_password(value)
        setattr(user, field, value)
    
    db.commit(); db.refresh(user)
    return user

def delete_user(db: Session, user_id: int) -> bool:
    user = get_user_by_id(db, user_id)
    if not user:
        return False
    user.is_active = False
    db.commit()
    return True
```