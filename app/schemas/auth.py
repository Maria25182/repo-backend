from pydantic import BaseModel, EmailStr, constr, validator
from typing import Optional

class LoginRequest(BaseModel):
    email: EmailStr
    password: constr(min_length=8, max_length=64)

    @validator('password')
    def validate_password_complexity(cls, password):
        if not any(char.isupper() for char in password):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(char.islower() for char in password):
            raise ValueError("Password must contain at least one lowercase letter")
        if not any(char.isdigit() for char in password):
            raise ValueError("Password must contain at least one numeric digit")
        return password

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict