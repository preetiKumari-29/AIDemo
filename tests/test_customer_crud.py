"""
Unit tests for customer CRUD operations.
"""
import pytest
from src.crud import CustomerCRUD
from src.models import CustomerCreate, CustomerUpdate


class TestCustomerCRUD:
    """Tests for CustomerCRUD class."""

    def test_create_customer(self, customer_crud, sample_customer_data):
        """Test creating a new customer via CRUD."""
        customer_data = CustomerCreate(**sample_customer_data)
        customer = customer_crud.create_customer(customer_data)

        assert customer is not None
        assert customer.customer_id > 0
        assert customer.first_name == "Test"
        assert customer.email == "test.customer@example.com"
        assert customer.created_at is not None
        assert customer.updated_at is not None

    def test_get_customer_success(self, customer_crud):
        """Test retrieving an existing customer."""
        customer = customer_crud.get_customer(1)

        assert customer is not None
        assert customer.customer_id == 1
        assert customer.first_name == "John"

    def test_get_customer_not_found(self, customer_crud):
        """Test retrieving a non-existent customer."""
        customer = customer_crud.get_customer(999)
        assert customer is None

    def test_get_all_customers(self, customer_crud):
        """Test retrieving all customers."""
        customers = customer_crud.get_all_customers()

        assert len(customers) > 0
        assert all(hasattr(c, "customer_id") for c in customers)
        assert all(hasattr(c, "email") for c in customers)

    def test_update_customer_success(self, customer_crud, sample_customer_update_data):
        """Test updating an existing customer."""
        update_data = CustomerUpdate(**sample_customer_update_data)
        customer = customer_crud.update_customer(1, update_data)

        assert customer is not None
        assert customer.customer_id == 1
        assert customer.first_name == "Updated"
        assert customer.email == "updated.customer@example.com"

    def test_update_customer_not_found(self, customer_crud):
        """Test updating a non-existent customer."""
        update_data = CustomerUpdate(first_name="Updated")
        customer = customer_crud.update_customer(999, update_data)
        assert customer is None

    def test_update_customer_partial(self, customer_crud):
        """Test updating only specific fields."""
        update_data = CustomerUpdate(first_name="PartialUpdate")
        customer = customer_crud.update_customer(1, update_data)

        assert customer.first_name == "PartialUpdate"
        assert customer.last_name == "Doe"  # Should remain unchanged

    def test_delete_customer_success(self, customer_crud):
        """Test deleting an existing customer."""
        success = customer_crud.delete_customer(1)

        assert success is True
        assert customer_crud.get_customer(1) is None

    def test_delete_customer_not_found(self, customer_crud):
        """Test deleting a non-existent customer."""
        success = customer_crud.delete_customer(999)
        assert success is False

    def test_get_customers_by_city(self, customer_crud):
        """Test filtering customers by city."""
        customers = customer_crud.get_customers_by_city("New York")

        assert len(customers) > 0
        assert all(c.city == "New York" for c in customers)

    def test_get_customers_by_state(self, customer_crud):
        """Test filtering customers by state."""
        customers = customer_crud.get_customers_by_state("CA")

        assert len(customers) > 0
        assert all(c.state == "CA" for c in customers)

    def test_search_customers(self, customer_crud):
        """Test searching for customers."""
        customers = customer_crud.search_customers("John")

        assert len(customers) > 0
        assert any("John" in c.first_name for c in customers)

    def test_get_customer_count(self, customer_crud):
        """Test getting customer count."""
        count = customer_crud.get_customer_count()

        assert count > 0
        assert isinstance(count, int)

    def test_customer_count_after_create(self, customer_crud, sample_customer_data):
        """Test customer count increases after creation."""
        initial_count = customer_crud.get_customer_count()

        customer_data = CustomerCreate(**sample_customer_data)
        customer_crud.create_customer(customer_data)

        new_count = customer_crud.get_customer_count()
        assert new_count == initial_count + 1

    def test_customer_count_after_delete(self, customer_crud):
        """Test customer count decreases after deletion."""
        initial_count = customer_crud.get_customer_count()

        customer_crud.delete_customer(1)

        new_count = customer_crud.get_customer_count()
        assert new_count == initial_count - 1

    def test_crud_workflow(self, customer_crud, sample_customer_data, sample_customer_update_data):
        """Test a complete CRUD workflow."""
        # Create
        customer_data = CustomerCreate(**sample_customer_data)
        created = customer_crud.create_customer(customer_data)
        assert created.customer_id > 0

        # Read
        retrieved = customer_crud.get_customer(created.customer_id)
        assert retrieved.first_name == "Test"

        # Update
        update_data = CustomerUpdate(**sample_customer_update_data)
        updated = customer_crud.update_customer(created.customer_id, update_data)
        assert updated.first_name == "Updated"

        # Delete
        success = customer_crud.delete_customer(created.customer_id)
        assert success is True
        assert customer_crud.get_customer(created.customer_id) is None

    def test_search_returns_customer_model(self, customer_crud):
        """Test that search returns proper Customer models."""
        customers = customer_crud.search_customers("John")

        assert len(customers) > 0
        for customer in customers:
            assert hasattr(customer, "customer_id")
            assert hasattr(customer, "first_name")
            assert hasattr(customer, "email")
            assert hasattr(customer, "created_at")
            assert hasattr(customer, "updated_at")

    def test_get_customers_by_city_returns_customer_model(self, customer_crud):
        """Test that get_customers_by_city returns proper Customer models."""
        customers = customer_crud.get_customers_by_city("New York")

        assert len(customers) > 0
        for customer in customers:
            assert hasattr(customer, "customer_id")
            assert hasattr(customer, "city")

    def test_get_customers_by_state_returns_customer_model(self, customer_crud):
        """Test that get_customers_by_state returns proper Customer models."""
        customers = customer_crud.get_customers_by_state("NY")

        assert len(customers) > 0
        for customer in customers:
            assert hasattr(customer, "customer_id")
            assert hasattr(customer, "state")
