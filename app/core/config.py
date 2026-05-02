from secrets import token_hex
from typing import Optional, List
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./app.db"
    SECRET_KEY: str = token_hex(32)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Enhanced CORS configuration
    CORS_ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "https://yourdomain.com"]
    CORS_ALLOWED_METHODS: List[str] = ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
    CORS_ALLOWED_HEADERS: List[str] = ["Content-Type", "Authorization", "X-Requested-With"]
    CORS_MAX_AGE: int = 3600
    CORS_ALLOW_CREDENTIALS: bool = True
    
    model_config = SettingsConfigDict(
        env_file=".env", 
        env_file_encoding="utf-8",
        extra="ignore"
    )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if self.SECRET_KEY == token_hex(32):
            print("WARNING: Using generated SECRET_KEY. Recommend setting a stable key in production.")

settings = Settings()