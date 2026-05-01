```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..schemas.user import UserResponse, UserUpdate, UserRole
from ..services.user_service import (
    get_users, 
    get_user_by_id, 
    update_user, 
    delete_user, 
    update_user_role
)
from ..dependencies.auth import get_current_user, require_role

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/", response_model=list[UserResponse], dependencies=[Depends(require_role(UserRole.ADMIN))])
def list_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_users(db, skip=skip, limit=limit)

@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int, 
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Allow users to view their own profile or admins to view any profile
    if current_user.id != user_id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized to view this user")
    
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.put("/{user_id}", response_model=UserResponse)
def update(
    user_id: int, 
    data: UserUpdate, 
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Allow users to update their own profile or admins to update any profile
    if current_user.id != user_id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized to update this user")
    
    user = update_user(db, user_id, data)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.put("/{user_id}/role", response_model=UserResponse, dependencies=[Depends(require_role(UserRole.ADMIN))])
def change_user_role(
    user_id: int, 
    role: UserRole,
    db: Session = Depends(get_db)
):
    user = update_user_role(db, user_id, role)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.delete("/{user_id}", status_code=204)
def remove_user(
    user_id: int, 
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Only admins can delete users
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized to delete users")
    
    if not delete_user(db, user_id):
        raise HTTPException(status_code=404, detail="User not found")
```

Key changes:
1. Added role-based access control
2. Added role change endpoint for admins
3. Added authorization checks for user operations
4. Used get_current_user dependency for authentication
5. Imported new role-related schemas and dependencies
6. Added more descriptive error messages
7. Implemented granular permission checks for different user actions

This implementation assumes the existence of:
- UserRole enum in schemas
- get_current_user and require_role dependencies
- update_user_role method in user service
- Additional role-related logic in user schemas and services