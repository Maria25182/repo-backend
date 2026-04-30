```python
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ..main import app
from ..core.database import Base, get_db
from ..core.security import create_access_token

engine = create_engine("sqlite:///./test_users.db", connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def valid_jwt_token():
    return create_access_token({"sub": "testuser@example.com"})

client = TestClient(app)

def test_list_users_empty():
    res = client.get("/users/")
    assert res.status_code == 200
    assert res.json() == []

def test_get_nonexistent_user():
    res = client.get("/users/999")
    assert res.status_code == 404

def test_unauthorized_access_to_users_endpoint():
    res = client.get("/users/", headers={})
    assert res.status_code == 401

def test_authorized_access_with_valid_jwt(valid_jwt_token):
    res = client.get("/users/", headers={"Authorization": f"Bearer {valid_jwt_token}"})
    assert res.status_code == 200

def test_create_user_invalid_password():
    user_data = {
        "email": "test@example.com", 
        "name": "Test User", 
        "password": "short"
    }
    res = client.post("/users/", json=user_data)
    assert res.status_code == 422

def test_create_user_invalid_name():
    user_data = {
        "email": "test@example.com", 
        "name": "", 
        "password": "StrongPassword123!"
    }
    res = client.post("/users/", json=user_data)
    assert res.status_code == 422

def test_create_duplicate_email():
    user_data = {
        "email": "duplicate@example.com", 
        "name": "Test User", 
        "password": "StrongPassword123!"
    }
    # First create should succeed
    res1 = client.post("/users/", json=user_data)
    assert res1.status_code == 201

    # Second create should fail with conflict
    res2 = client.post("/users/", json=user_data)
    assert res2.status_code == 409
```

Key changes and additions:
- Added JWT token fixture for authenticated tests
- Added test for unauthorized access to /users
- Added test for authorized access with valid JWT
- Added tests for invalid password and name during user creation
- Added test for handling duplicate email scenario
- Expanded error handling and validation test coverage
- Kept existing core test scenarios intact