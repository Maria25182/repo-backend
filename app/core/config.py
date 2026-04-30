from pydantic_settings import BaseSettings
from pydantic import validator
import secrets

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./app.db"
    SECRET_KEY: str = "change-me-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    @validator('SECRET_KEY')
    def validate_secret_key(cls, secret_key):
        if not secret_key or secret_key == "change-me-in-production":
            raise ValueError(
                "SECRET_KEY must be set to a secure random value. "
                "Use `secrets.token_urlsafe(32)` to generate a secure key."
            )
        
        if len(secret_key) < 32:
            raise ValueError(
                "SECRET_KEY must be at least 32 characters long for adequate security. "
                "Consider generating a new key with `secrets.token_urlsafe(32)`."
            )
        
        return secret_key

    class Config:
        env_file = ".env"

settings = Settings()