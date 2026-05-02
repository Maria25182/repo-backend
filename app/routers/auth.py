```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from uuid import uuid4

from ..core.database import get_db
from ..core.security import (
    verify_password, 
    create_access_token, 
    create_refresh_token, 
    decode_token,
    hash_password
)
from ..schemas.auth import (
    LoginRequest, 
    TokenResponse, 
    RefreshTokenRequest, 
    PasswordResetRequest,
    PasswordResetConfirmRequest
)
from ..schemas.user import UserCreate, UserResponse
from ..services.user_service import get_user_by_email, create_user
from ..models.user import User
from ..services.email_service import send_password_reset_email

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login", response_model=TokenResponse)
def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    user = get_user_by_email(db, credentials.email)
    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales inválidas")
    
    access_token = create_access_token({"sub": str(user.id), "email": user.email})
    refresh_token = create_refresh_token({"sub": str(user.id), "email": user.email})
    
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
        # Decode and validate refresh token
        payload = decode_token(token_data.refresh_token)
        user_id = payload.get("sub")
        email = payload.get("email")
        
        # Verify user exists
        user = db.query(User).filter(User.id == user_id, User.email == email).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
        
        # Generate new access and refresh tokens
        new_access_token = create_access_token({"sub": str(user.id), "email": user.email})
        new_refresh_token = create_refresh_token({"sub": str(user.id), "email": user.email})
        
        return {
            "access_token": new_access_token,
            "refresh_token": new_refresh_token, 
            "token_type": "bearer",
            "user": {"id": user.id, "name": user.name, "email": user.email}
        }
    
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")

@router.post("/password-reset-request")
def password_reset_request(request: PasswordResetRequest, db: Session = Depends(get_db)):
    user = get_user_by_email(db, request.email)
    
    if not user:
        # Do not reveal if email exists to prevent email enumeration
        return {"message": "Si el email existe, se ha enviado un enlace de restablecimiento"}
    
    # Generate a unique reset token with 1-hour expiration
    reset_token = str(uuid4())
    reset_token_expires = datetime.utcnow() + timedelta(hours=1)
    
    # Update user with reset token and expiration
    user.reset_password_token = reset_token
    user.reset_token_expires_at = reset_token_expires
    
    db.commit()
    
    # Send password reset email
    send_password_reset_email(user.email, reset_token)
    
    return {"message": "Si el email existe, se ha enviado un enlace de restablecimiento"}

@router.post("/password-reset-confirm")
def password_reset_confirm(request: PasswordResetConfirmRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(
        User.reset_password_token == request.reset_token,
        User.reset_token_expires_at > datetime.utcnow()
    ).first()
    
    if not user:
        raise HTTPException(status_code=400, detail="Token inválido o expirado")
    
    # Update password and clear reset token
    user.hashed_password = hash_password(request.new_password)
    user.reset_password_token = None
    user.reset_token_expires_at = None
    
    db.commit()
    
    return {"message": "Contraseña restablecida exitosamente"}
```