
import os

import pytest
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from main import app
from database import Base, get_db


# Load database URLs from .env
load_dotenv()

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if not TEST_DATABASE_URL:
    raise RuntimeError(
        "TEST_DATABASE_URL is missing from .env file"
    )


# Create PostgreSQL test database engine
test_engine = create_engine(
    TEST_DATABASE_URL,
    pool_pre_ping=True
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


# Override the application's database dependency
def override_get_db():
    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()


# Pytest fixture: prepare a clean test database
@pytest.fixture
def client():

    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()

    Base.metadata.drop_all(bind=test_engine)


# TEST 1: Home API
def test_home(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == (
        "Employee Management System API is running"
    )


# TEST 2: Create employee
def test_create_employee(client):
    employee_data = {
        "employee_code": "TEST001",
        "first_name": "Test",
        "last_name": "Employee",
        "email": "test001@example.com",
        "department": "IT",
        "salary": 30000
    }

    response = client.post(
        "/employees",
        json=employee_data
    )

    assert response.status_code == 201
    assert response.json()["employee_code"] == "TEST001"


# TEST 3: Get all employees
def test_get_employees(client):
    employee_data = {
        "employee_code": "TEST002",
        "first_name": "Rahul",
        "last_name": "Sharma",
        "email": "rahul.test@example.com",
        "department": "IT",
        "salary": 40000
    }

    client.post("/employees", json=employee_data)

    response = client.get("/employees")

    assert response.status_code == 200
    assert len(response.json()) == 1


# TEST 4: Invalid email validation
def test_invalid_email(client):
    employee_data = {
        "employee_code": "TEST003",
        "first_name": "Test",
        "last_name": "User",
        "email": "invalid-email",
        "department": "HR",
        "salary": 30000
    }

    response = client.post(
        "/employees",
        json=employee_data
    )

    assert response.status_code == 422


# TEST 5: Duplicate employee validation
def test_duplicate_employee(client):
    employee_data = {
        "employee_code": "TEST004",
        "first_name": "Amit",
        "last_name": "Shah",
        "email": "amit.test@example.com",
        "department": "Finance",
        "salary": 35000
    }

    first_response = client.post(
        "/employees",
        json=employee_data
    )

    second_response = client.post(
        "/employees",
        json=employee_data
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


# TEST 6: Employee not found
def test_employee_not_found(client):
    response = client.get("/employees/999999")

    assert response.status_code == 404
