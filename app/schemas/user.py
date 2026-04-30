from pydantic import BaseModel, EmailStr, Field, validator
from datetime import datetime
from typing import Optional
import re

class UserCreate(BaseModel):
    name: str = Field(
        ..., 
        min_length=2, 
        max_length=50, 
        description="Nombre de usuario"
    )
    email: EmailStr
    password: str = Field(
        ..., 
        min_length=8, 
        description="Contraseña"
    )

    @validator('password')
    def validate_password_complexity(cls, password):
        # Debe contener al menos:
        # - Una mayúscula
        # - Una minúscula 
        # - Un número
        if not re.search(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).+$', password):
            raise ValueError(
                'La contraseña debe contener al menos una mayúscula, '
                'una minúscula y un número'
            )
        return password

class UserUpdate(BaseModel):
    name: Optional[str] = Field(
        None, 
        min_length=2, 
        max_length=50, 
        description="Nombre de usuario"
    )
    email: Optional[EmailStr] = None
    
    @validator('name', always=True)
    def validate_name_if_provided(cls, name):
        return name

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True