```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..schemas.user import UserResponse, UserUpdate
from ..services.user_service import get_users, get_user_by_id, update_user, delete_user
from ..dependencies.auth import get_current_user, require_role

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/", response_model=list[UserResponse], dependencies=[Depends(require_role(["admin"]))])
def list_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_users(db, skip=skip, limit=limit)

@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int, 
    db: Session = Depends(get_db), 
    current_user: dict = Depends(get_current_user)
):
    # Allow users to view their own profile or admin to view any profile
    if current_user['role'] != 'admin' and current_user['id'] != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to view this user")
    
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.put("/{user_id}", response_model=UserResponse)
def update(
    user_id: int, 
    data: UserUpdate, 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    # Allow users to update their own profile or admin to update any profile
    if current_user['role'] != 'admin' and current_user['id'] != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to update this user")

    user = update_user(db, user_id, data)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.delete("/{user_id}", status_code=204)
def remove_user(
    user_id: int, 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    # Only allow admin to delete users
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="Not authorized to delete users")

    if not delete_user(db, user_id):
        raise HTTPException(status_code=404, detail="User not found")
```

Key changes:
- Added role-based access control using `get_current_user`
- Implemented authorization checks for different endpoints
- Added dependencies to validate user roles and permissions
- Improved error messages and handled unauthorized access scenarios
- Maintained existing functionality while adding security layers

Note: This implementation assumes you have:
1. An authentication dependency `get_current_user`
2. A role-checking dependency `require_role`
3. A method to extract user role and ID from the current authenticated user