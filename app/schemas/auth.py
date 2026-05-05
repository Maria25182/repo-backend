from pydantic import BaseModel, EmailStr, validator
from typing import Optional
import re

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

    @validator('password')
    def validate_password_complexity(cls, password):
        # Validate minimum length
        if len(password) < 8:
            raise ValueError("Password must be at least 8 characters long")
        
        # Validate special characters
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            raise ValueError("Password must contain at least one special character")
        
        # Validate numbers
        if not re.search(r'\d', password):
            raise ValueError("Password must contain at least one number")
        
        # Validate uppercase and lowercase letters
        if not re.search(r'[A-Z]', password) or not re.search(r'[a-z]', password):
            raise ValueError("Password must contain both uppercase and lowercase letters")
        
        # Validate against common passwords
        common_passwords = ['password', '123456', 'qwerty', 'admin']
        if password.lower() in common_passwords:
            raise ValueError("Password is too common and not allowed")
        
        return password

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict