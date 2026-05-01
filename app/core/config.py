```python
from pydantic_settings import BaseSettings
import os
from typing import List

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./app.db"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-me-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # CORS Configuration
    ALLOWED_ORIGINS: List[str] = [
        "https://example.com",
        "http://localhost:3000",
        "https://localhost:3000"
    ]
    ALLOWED_METHODS: List[str] = [
        "GET",
        "POST", 
        "PUT", 
        "DELETE", 
        "OPTIONS"
    ]
    ALLOWED_HEADERS: List[str] = [
        "Content-Type",
        "Authorization", 
        "Accept",
        "X-Requested-With"
    ]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
```