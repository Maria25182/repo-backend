from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..core.security import verify_password, create_access_token, validate_password_complexity
from ..schemas.auth import LoginRequest, TokenResponse
from ..schemas.user import UserCreate, UserResponse
from ..services.user_service import get_user_by_email, create_user
from ..core.logging import log_login_event

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login", response_model=TokenResponse)
def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    try:
        user = get_user_by_email(db, credentials.email)
        if not user or not verify_password(credentials.password, user.hashed_password):
            log_login_event(credentials.email, success=False)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail="Invalid credentials: Email or password is incorrect"
            )
        
        token = create_access_token({"sub": str(user.id), "email": user.email})
        log_login_event(credentials.email, success=True)
        return {
            "access_token": token, 
            "token_type": "bearer", 
            "user": {
                "id": user.id, 
                "name": user.name, 
                "email": user.email
            }
        }
    except Exception as e:
        log_login_event(credentials.email, success=False)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail="An unexpected error occurred during login"
        )

@router.post("/register", response_model=UserResponse, status_code=201)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    try:
        # Check if email already exists
        if get_user_by_email(db, user_data.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail="Email is already registered"
            )
        
        # Validate password complexity before creating user
        validate_password_complexity(user_data.password)
        
        return create_user(db, user_data)
    except HTTPException:
        # Re-raise validation and existing email errors
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail="An unexpected error occurred during registration"
        )