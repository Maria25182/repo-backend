```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta
from ..core.database import get_db
from ..core.security import (
    verify_password, 
    create_access_token, 
    create_refresh_token,
    decode_refresh_token
)
from ..schemas.auth import LoginRequest, TokenResponse, RefreshTokenRequest
from ..schemas.user import UserCreate, UserResponse
from ..services.user_service import get_user_by_email, create_user, update_user_refresh_token

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login", response_model=TokenResponse)
def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    user = get_user_by_email(db, credentials.email)
    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales inválidas")
    
    access_token = create_access_token({"sub": str(user.id), "email": user.email})
    refresh_token = create_refresh_token({"sub": str(user.id), "email": user.email})
    
    # Store the refresh token in the database
    update_user_refresh_token(db, user.id, refresh_token)
    
    return {
        "access_token": access_token, 
        "refresh_token": refresh_token,
        "token_type": "bearer", 
        "user": {"id": user.id, "name": user.name, "email": user.email}
    }

@router.post("/register", response_model=UserResponse, status_code=201)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    if get_user_by_email(db, user_data.email):
        raise HTTPException(status_code=400, detail="El email ya está registrado")
    return create_user(db, user_data)

@router.post("/refresh", response_model=TokenResponse)
def refresh_token(token_data: RefreshTokenRequest, db: Session = Depends(get_db)):
    try:
        # Decode and validate the refresh token
        payload = decode_refresh_token(token_data.refresh_token)
        user_id = payload.get("sub")
        email = payload.get("email")
        
        # Find the user and verify the refresh token
        user = get_user_by_email(db, email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail="Invalid refresh token"
            )
        
        # Generate new access and refresh tokens
        new_access_token = create_access_token({"sub": str(user.id), "email": user.email})
        new_refresh_token = create_refresh_token({"sub": str(user.id), "email": user.email})
        
        # Update the refresh token in the database
        update_user_refresh_token(db, user.id, new_refresh_token)
        
        return {
            "access_token": new_access_token, 
            "refresh_token": new_refresh_token,
            "token_type": "bearer", 
            "user": {"id": user.id, "name": user.name, "email": user.email}
        }
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Could not validate refresh token"
        )
```