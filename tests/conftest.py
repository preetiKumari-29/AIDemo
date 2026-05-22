"""
Pytest configuration and fixtures for customer tests.
"""
import pytest
from datetime import datetime
from fastapi.testclient import TestClient
from src.main import app
from src.database import db, MockDatabase
from src.models import CustomerCreate


@pytest.fixture
def client():
    """
    Provide a test client for the FastAPI application.

    Yields:
        TestClient: FastAPI test client
    """
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def reset_database():
    """
    Reset the database before each test.

    This ensures test isolation and prevents data leakage between tests.
    """
    # Clear the database
    db.clear()
    # Reload mock data
    db._load_mock_data()
    yield
    # Cleanup after test
    db.clear()


@pytest.fixture
def sample_customer_data():
    """
    Provide sample customer data for testing.

    Returns:
        dict: Sample customer data
    """
    return {
        "first_name": "Test",
        "last_name": "Customer",
        "email": "test.customer@example.com",
        "phone": "+1-555-0199",
        "address": "999 Test St",
        "city": "Test City",
        "state": "TC",
        "zip_code": "99999",
        "country": "TestLand",
    }


@pytest.fixture
def sample_customer_update_data():
    """
    Provide sample customer update data for testing.

    Returns:
        dict: Sample customer update data
    """
    return {
        "first_name": "Updated",
        "last_name": "Customer",
        "email": "updated.customer@example.com",
        "phone": "+1-555-9999",
    }


@pytest.fixture
def invalid_customer_data():
    """
    Provide invalid customer data for testing validation.

    Returns:
        dict: Invalid customer data
    """
    return {
        "first_name": "",  # Empty name
        "last_name": "Customer",
        "email": "invalid-email",  # Invalid email
        "phone": "123",  # Too short
        "address": "123 Main St",
        "city": "City",
        "state": "ST",
        "zip_code": "12345",
    }


@pytest.fixture
def customer_crud():
    """
    Provide CRUD operations instance.

    Returns:
        CustomerCRUD: CRUD operations instance
    """
    from src.crud import CustomerCRUD
    return CustomerCRUD


@pytest.fixture
def mock_database():
    """
    Provide mock database instance.

    Returns:
        MockDatabase: Mock database instance
    """
    return db
