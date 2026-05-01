import pytest
from app.services.auth import validate_login
from app.models.user import User
from app.exceptions import AuthenticationError

def test_valid_login_credentials():
    """Test successful login with valid credentials."""
    valid_username = "testuser"
    valid_password = "strongpassword123"
    
    # Assuming validate_login returns a user object on successful authentication
    result = validate_login(valid_username, valid_password)
    assert result is not None
    assert isinstance(result, User)

def test_invalid_username():
    """Test login attempt with non-existent username."""
    with pytest.raises(AuthenticationError):
        validate_login("nonexistent_user", "anypassword")

def test_incorrect_password():
    """Test login attempt with incorrect password."""
    with pytest.raises(AuthenticationError):
        validate_login("testuser", "wrongpassword")

def test_empty_credentials():
    """Test login attempt with empty username or password."""
    with pytest.raises(ValueError):
        validate_login("", "password")
    
    with pytest.raises(ValueError):
        validate_login("username", "")

def test_case_sensitivity():
    """Test username case sensitivity."""
    with pytest.raises(AuthenticationError):
        validate_login("TestUser", "strongpassword123")

def test_login_with_whitespace():
    """Test login with whitespace in credentials."""
    with pytest.raises(ValueError):
        validate_login(" testuser ", " strongpassword123 ")