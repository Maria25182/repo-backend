from typing import Dict, List
import re

def validate_password(password: str) -> Dict[str, List[str]]:
    """
    Validate password complexity and strength.

    Args:
        password (str): Password to validate

    Returns:
        Dict[str, List[str]]: Dictionary containing validation errors, if any
    """
    errors = []

    # Length requirement
    if len(password) < 12:
        errors.append("Password must be at least 12 characters long")

    # Uppercase letter requirement
    if not re.search(r'[A-Z]', password):
        errors.append("Password must contain at least one uppercase letter")

    # Lowercase letter requirement
    if not re.search(r'[a-z]', password):
        errors.append("Password must contain at least one lowercase letter")

    # Number requirement
    if not re.search(r'\d', password):
        errors.append("Password must contain at least one number")

    # Special character requirement
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        errors.append("Password must contain at least one special character")

    # Consecutive repeated characters check
    if re.search(r'(.)\1{2,}', password):
        errors.append("Password cannot have more than two consecutive repeated characters")

    return {
        "is_valid": len(errors) == 0,
        "errors": errors
    }