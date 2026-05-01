```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..core.security import verify_password, create_access_token, get_password_hash
from ..schemas.auth import LoginRequest, TokenResponse
from ..schemas.user import UserCreate, UserResponse
from ..services.user_service import get_user_by_email, create_user
from sqlalchemy.exc import SQLAlchemyError

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login", response_model=TokenResponse)
def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    try:
        # Validate email format (basic)
        if not credentials.email or '@' not in credentials.email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail="Formato de correo electrónico inválido"
            )

        # Verify user exists
        user = get_user_by_email(db, credentials.email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail="Usuario no encontrado"
            )

        # Verify password
        if not verify_password(credentials.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail="Contraseña incorrecta"
            )

        # Create access token
        token = create_access_token({"sub": str(user.id), "email": user.email})
        return {
            "access_token": token, 
            "token_type": "bearer", 
            "user": {
                "id": user.id, 
                "name": user.name, 
                "email": user.email
            }
        }
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail="Error de base de datos durante el inicio de sesión"
        )

@router.post("/register", response_model=UserResponse, status_code=201)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    try:
        # Validate email format
        if not user_data.email or '@' not in user_data.email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail="Formato de correo electrónico inválido"
            )

        # Check if email already exists
        existing_user = get_user_by_email(db, user_data.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail="El correo electrónico ya está registrado"
            )

        # Validate password strength (example criteria)
        if len(user_data.password) < 8:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail="La contraseña debe tener al menos 8 caracteres"
            )

        # Hash password before creating user
        hashed_password = get_password_hash(user_data.password)
        user_data.password = hashed_password  # Replace plain password with hashed

        return create_user(db, user_data)
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail="Error de base de datos durante el registro"
        )
```

This implementation includes:
- More specific error messages
- Email format validation
- Password strength check
- Handling of database-related errors
- Better separation of error scenarios
- Consistent error response formats
- Password hashing during user registration
- Explicit error handling for different authentication scenarios

The code maintains the existing structure while adding robust error handling and validation.