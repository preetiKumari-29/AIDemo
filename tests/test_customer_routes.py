"""
Unit tests for customer API routes/endpoints.
"""
import pytest
import json
from src.models import CustomerCreate


class TestCustomerRoutes:
    """Tests for customer API endpoints."""

    def test_root_endpoint(self, client):
        """Test the root endpoint."""
        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Welcome to Customer Details API"
        assert "endpoints" in data
        assert "version" in data

    def test_health_check_endpoint(self, client):
        """Test the health check endpoint."""
        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    def test_list_customers_success(self, client):
        """Test listing customers."""
        response = client.get("/api/customers/")

        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert len(data["items"]) > 0

    def test_list_customers_pagination(self, client):
        """Test customer listing with pagination."""
        response = client.get("/api/customers/?skip=0&limit=2")

        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) <= 2

    def test_list_customers_with_city_filter(self, client):
        """Test customer listing with city filter."""
        response = client.get("/api/customers/?city=New%20York")

        assert response.status_code == 200
        data = response.json()
        assert all(c["city"] == "New York" for c in data["items"])

    def test_list_customers_with_state_filter(self, client):
        """Test customer listing with state filter."""
        response = client.get("/api/customers/?state=CA")

        assert response.status_code == 200
        data = response.json()
        assert all(c["state"] == "CA" for c in data["items"])

    def test_list_customers_with_search(self, client):
        """Test customer listing with search."""
        response = client.get("/api/customers/?search=John")

        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) > 0

    def test_create_customer_success(self, client, sample_customer_data):
        """Test creating a new customer."""
        response = client.post("/api/customers/", json=sample_customer_data)

        assert response.status_code == 201
        data = response.json()
        assert data["first_name"] == "Test"
        assert data["email"] == "test.customer@example.com"
        assert data["customer_id"] > 0
        assert "created_at" in data
        assert "updated_at" in data

    def test_create_customer_invalid_email(self, client):
        """Test creating customer with invalid email."""
        invalid_data = {
            "first_name": "Test",
            "last_name": "Customer",
            "email": "invalid-email",
            "phone": "+1-555-0199",
            "address": "123 Test St",
            "city": "Test City",
            "state": "TC",
            "zip_code": "99999",
        }

        response = client.post("/api/customers/", json=invalid_data)

        assert response.status_code == 422  # Validation error

    def test_create_customer_missing_field(self, client):
        """Test creating customer with missing required field."""
        invalid_data = {
            "first_name": "Test",
            "last_name": "Customer",
            # Missing email
            "phone": "+1-555-0199",
            "address": "123 Test St",
            "city": "Test City",
            "state": "TC",
            "zip_code": "99999",
        }

        response = client.post("/api/customers/", json=invalid_data)

        assert response.status_code == 422

    def test_create_customer_empty_name(self, client):
        """Test creating customer with empty name."""
        invalid_data = {
            "first_name": "",
            "last_name": "Customer",
            "email": "test@example.com",
            "phone": "+1-555-0199",
            "address": "123 Test St",
            "city": "Test City",
            "state": "TC",
            "zip_code": "99999",
        }

        response = client.post("/api/customers/", json=invalid_data)

        assert response.status_code == 422

    def test_get_customer_success(self, client):
        """Test retrieving a specific customer."""
        response = client.get("/api/customers/1")

        assert response.status_code == 200
        data = response.json()
        assert data["customer_id"] == 1
        assert "first_name" in data
        assert "email" in data

    def test_get_customer_not_found(self, client):
        """Test retrieving a non-existent customer."""
        response = client.get("/api/customers/999")

        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"].lower()

    def test_update_customer_success(self, client, sample_customer_update_data):
        """Test updating a customer."""
        response = client.put("/api/customers/1", json=sample_customer_update_data)

        assert response.status_code == 200
        data = response.json()
        assert data["customer_id"] == 1
        assert data["first_name"] == "Updated"
        assert data["email"] == "updated.customer@example.com"

    def test_update_customer_partial(self, client):
        """Test updating only specific customer fields."""
        update_data = {"first_name": "PartialUpdate"}
        response = client.put("/api/customers/1", json=update_data)

        assert response.status_code == 200
        data = response.json()
        assert data["first_name"] == "PartialUpdate"
        assert data["last_name"] == "Doe"  # Should remain unchanged

    def test_update_customer_not_found(self, client):
        """Test updating a non-existent customer."""
        update_data = {"first_name": "Updated"}
        response = client.put("/api/customers/999", json=update_data)

        assert response.status_code == 404

    def test_update_customer_invalid_email(self, client):
        """Test updating customer with invalid email."""
        update_data = {"email": "invalid-email"}
        response = client.put("/api/customers/1", json=update_data)

        assert response.status_code == 422

    def test_delete_customer_success(self, client):
        """Test deleting a customer."""
        # First verify customer exists
        get_response = client.get("/api/customers/1")
        assert get_response.status_code == 200

        # Delete the customer
        delete_response = client.delete("/api/customers/1")
        assert delete_response.status_code == 204

        # Verify customer is deleted
        get_response = client.get("/api/customers/1")
        assert get_response.status_code == 404

    def test_delete_customer_not_found(self, client):
        """Test deleting a non-existent customer."""
        response = client.delete("/api/customers/999")

        assert response.status_code == 404

    def test_customer_stats_endpoint(self, client):
        """Test the customer statistics endpoint."""
        response = client.get("/api/customers/stats/count")

        assert response.status_code == 200
        data = response.json()
        assert "total_customers" in data
        assert data["total_customers"] > 0

    def test_create_and_list_new_customer(self, client, sample_customer_data):
        """Test that newly created customer appears in list."""
        # Create
        create_response = client.post("/api/customers/", json=sample_customer_data)
        assert create_response.status_code == 201
        created_id = create_response.json()["customer_id"]

        # List and verify
        list_response = client.get("/api/customers/")
        assert list_response.status_code == 200
        items = list_response.json()["items"]
        assert any(c["customer_id"] == created_id for c in items)

    def test_update_and_verify(self, client, sample_customer_update_data):
        """Test that updated customer has new values."""
        # Update
        update_response = client.put("/api/customers/1", json=sample_customer_update_data)
        assert update_response.status_code == 200

        # Get and verify
        get_response = client.get("/api/customers/1")
        assert get_response.status_code == 200
        data = get_response.json()
        assert data["first_name"] == sample_customer_update_data["first_name"]
        assert data["email"] == sample_customer_update_data["email"]

    def test_full_crud_workflow_via_api(self, client, sample_customer_data, sample_customer_update_data):
        """Test complete CRUD workflow via API."""
        # Create
        create_response = client.post("/api/customers/", json=sample_customer_data)
        assert create_response.status_code == 201
        customer_id = create_response.json()["customer_id"]

        # Read
        get_response = client.get(f"/api/customers/{customer_id}")
        assert get_response.status_code == 200
        assert get_response.json()["first_name"] == "Test"

        # Update
        update_response = client.put(f"/api/customers/{customer_id}", json=sample_customer_update_data)
        assert update_response.status_code == 200
        assert update_response.json()["first_name"] == "Updated"

        # Delete
        delete_response = client.delete(f"/api/customers/{customer_id}")
        assert delete_response.status_code == 204

        # Verify deletion
        get_response = client.get(f"/api/customers/{customer_id}")
        assert get_response.status_code == 404

    def test_response_headers(self, client):
        """Test that API returns correct response headers."""
        response = client.get("/api/customers/")

        assert response.headers["content-type"] == "application/json"

    def test_pagination_defaults(self, client):
        """Test pagination default values."""
        response = client.get("/api/customers/")

        assert response.status_code == 200
        data = response.json()
        assert "page" in data
        assert "per_page" in data

    def test_search_case_insensitive(self, client):
        """Test that search is case-insensitive."""
        response = client.get("/api/customers/?search=JOHN")

        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) > 0
