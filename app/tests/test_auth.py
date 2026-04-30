import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ..main import app
from ..core.database import Base, get_db

engine = create_engine("sqlite:///./test_auth.db", connect_args={"check_same_thread": False})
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

client = TestClient(app)

def test_register_user():
    res = client.post("/auth/register", json={"name":"Test","email":"test@test.com","password":"pass1234"})
    assert res.status_code == 201
    assert res.json()["email"] == "test@test.com"

def test_login_valid():
    client.post("/auth/register", json={"name":"Test","email":"test@test.com","password":"pass1234"})
    res = client.post("/auth/login", json={"email":"test@test.com","password":"pass1234"})
    assert res.status_code == 200
    assert "access_token" in res.json()

def test_login_invalid():
    res = client.post("/auth/login", json={"email":"no@no.com","password":"wrong"})
    assert res.status_code == 401

def test_duplicate_email():
    client.post("/auth/register", json={"name":"A","email":"dup@dup.com","password":"pass1234"})
    res = client.post("/auth/register", json={"name":"B","email":"dup@dup.com","password":"pass1234"})
    assert res.status_code == 400
