"""
Unit tests for database operations.
"""
import pytest
from datetime import datetime
from src.database import MockDatabase, db
from src.models import CustomerCreate, CustomerUpdate


class TestMockDatabase:
    """Tests for MockDatabase class."""

    def test_database_initialization(self, mock_database):
        """Test that database initializes with mock data."""
        assert mock_database.get_customer_count() == 5
        assert len(mock_database.get_all_customers()) == 5

    def test_get_all_customers(self, mock_database):
        """Test retrieving all customers."""
        customers = mock_database.get_all_customers()
        assert len(customers) == 5
        assert all(hasattr(c, "customer_id") for c in customers)
        assert all(hasattr(c, "email") for c in customers)

    def test_get_customer_by_id_success(self, mock_database):
        """Test retrieving an existing customer by ID."""
        customer = mock_database.get_customer_by_id(1)
        assert customer is not None
        assert customer.customer_id == 1
        assert customer.first_name == "John"
        assert customer.email == "john.doe@example.com"

    def test_get_customer_by_id_not_found(self, mock_database):
        """Test retrieving a non-existent customer."""
        customer = mock_database.get_customer_by_id(999)
        assert customer is None

    def test_create_customer(self, mock_database, sample_customer_data):
        """Test creating a new customer."""
        customer_data = CustomerCreate(**sample_customer_data)
        initial_count = mock_database.get_customer_count()

        customer = mock_database.create_customer(customer_data)

        assert customer is not None
        assert customer.customer_id > 0
        assert customer.first_name == "Test"
        assert customer.email == "test.customer@example.com"
        assert mock_database.get_customer_count() == initial_count + 1

    def test_update_customer_success(self, mock_database):
        """Test updating an existing customer."""
        update_data = CustomerUpdate(
            first_name="UpdatedJohn",
            email="updated.john@example.com",
        )

        customer = mock_database.update_customer(1, update_data)

        assert customer is not None
        assert customer.first_name == "UpdatedJohn"
        assert customer.email == "updated.john@example.com"
        assert customer.last_name == "Doe"  # Unchanged

    def test_update_customer_not_found(self, mock_database):
        """Test updating a non-existent customer."""
        update_data = CustomerUpdate(first_name="New")

        customer = mock_database.update_customer(999, update_data)

        assert customer is None

    def test_delete_customer_success(self, mock_database):
        """Test deleting an existing customer."""
        initial_count = mock_database.get_customer_count()

        success = mock_database.delete_customer(1)

        assert success is True
        assert mock_database.get_customer_count() == initial_count - 1
        assert mock_database.get_customer_by_id(1) is None

    def test_delete_customer_not_found(self, mock_database):
        """Test deleting a non-existent customer."""
        success = mock_database.delete_customer(999)
        assert success is False

    def test_get_customers_by_city(self, mock_database):
        """Test filtering customers by city."""
        customers = mock_database.get_customers_by_city("New York")
        assert len(customers) == 1
        assert customers[0].city == "New York"
        assert customers[0].first_name == "John"

    def test_get_customers_by_city_case_insensitive(self, mock_database):
        """Test city filtering is case-insensitive."""
        customers = mock_database.get_customers_by_city("new york")
        assert len(customers) == 1

    def test_get_customers_by_city_no_results(self, mock_database):
        """Test city filtering with no matches."""
        customers = mock_database.get_customers_by_city("NonExistentCity")
        assert len(customers) == 0

    def test_get_customers_by_state(self, mock_database):
        """Test filtering customers by state."""
        customers = mock_database.get_customers_by_state("CA")
        assert len(customers) == 1
        assert customers[0].state == "CA"

    def test_search_customers_by_first_name(self, mock_database):
        """Test searching customers by first name.

        Searching "John" matches 'John Doe' (first_name) and
        'Robert Johnson' (last_name contains 'John'), so 2 results are expected.
        """
        customers = mock_database.search_customers("John")
        assert len(customers) == 2
        assert any(c.first_name == "John" for c in customers)

    def test_search_customers_by_last_name(self, mock_database):
        """Test searching customers by last name."""
        customers = mock_database.search_customers("Smith")
        assert len(customers) == 1
        assert customers[0].last_name == "Smith"

    def test_search_customers_by_email(self, mock_database):
        """Test searching customers by email."""
        customers = mock_database.search_customers("robert.johnson")
        assert len(customers) == 1
        assert customers[0].email == "robert.johnson@example.com"

    def test_search_customers_case_insensitive(self, mock_database):
        """Test search is case-insensitive."""
        customers = mock_database.search_customers("emily")
        assert len(customers) == 1
        assert customers[0].first_name == "Emily"

    def test_search_customers_no_results(self, mock_database):
        """Test search with no matches."""
        customers = mock_database.search_customers("NonExistent")
        assert len(customers) == 0

    def test_get_customer_count(self, mock_database):
        """Test getting customer count."""
        count = mock_database.get_customer_count()
        assert count == 5

    def test_clear_database(self, mock_database):
        """Test clearing all customers."""
        mock_database.clear()
        assert mock_database.get_customer_count() == 0
        assert len(mock_database.get_all_customers()) == 0

    def test_update_timestamp_on_customer_update(self, mock_database):
        """Test that updated_at timestamp is updated."""
        original_customer = mock_database.get_customer_by_id(1)
        original_updated_at = original_customer.updated_at

        # Wait a tiny bit to ensure timestamp difference
        import time
        time.sleep(0.01)

        update_data = CustomerUpdate(first_name="NewName")
        updated_customer = mock_database.update_customer(1, update_data)

        assert updated_customer.updated_at > original_updated_at

    def test_created_at_timestamp_on_customer_creation(self, mock_database, sample_customer_data):
        """Test that created_at timestamp is set on creation."""
        customer_data = CustomerCreate(**sample_customer_data)
        customer = mock_database.create_customer(customer_data)

        assert customer.created_at is not None
        assert isinstance(customer.created_at, datetime)

    def test_multiple_operations_sequence(self, mock_database):
        """Test a sequence of multiple operations."""
        # Create
        new_customer_data = CustomerCreate(
            first_name="Sequence",
            last_name="Test",
            email="sequence.test@example.com",
            phone="+1-555-0199",
            address="999 Test St",
            city="Test City",
            state="TC",
            zip_code="99999",
        )
        customer = mock_database.create_customer(new_customer_data)
        customer_id = customer.customer_id

        # Retrieve
        retrieved = mock_database.get_customer_by_id(customer_id)
        assert retrieved.first_name == "Sequence"

        # Update
        update_data = CustomerUpdate(city="Updated City")
        updated = mock_database.update_customer(customer_id, update_data)
        assert updated.city == "Updated City"

        # Delete
        success = mock_database.delete_customer(customer_id)
        assert success is True
        assert mock_database.get_customer_by_id(customer_id) is None
