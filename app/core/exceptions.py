from typing import Optional, Dict, Any
from fastapi import HTTPException, status


class AuthenticationError(HTTPException):
    def __init__(
        self,
        detail: str = "Authentication failed",
        headers: Optional[Dict[str, str]] = None
    ):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers=headers or {"WWW-Authenticate": "Bearer"}
        )


class ValidationError(HTTPException):
    def __init__(
        self,
        detail: str = "Validation error",
        errors: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "message": detail,
                "errors": errors or {}
            }
        )


class ResourceNotFoundError(HTTPException):
    def __init__(
        self,
        resource_type: str,
        resource_id: Optional[str] = None
    ):
        detail = f"{resource_type.capitalize()} not found"
        if resource_id:
            detail += f" with ID {resource_id}"

        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail
        )


class PermissionDeniedError(HTTPException):
    def __init__(
        self,
        detail: str = "Permission denied",
        required_permission: Optional[str] = None
    ):
        if required_permission:
            detail += f": {required_permission} access required"

        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail
        )