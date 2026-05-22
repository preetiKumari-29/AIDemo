"""
Mock database implementation with in-memory storage.
"""
from typing import Dict, List, Optional
from datetime import datetime
from .schemas import CustomerSchema
from .models import CustomerCreate, CustomerUpdate


class MockDatabase:
    """In-memory database for customer storage."""

    def __init__(self):
        """Initialize the mock database with sample data."""
        self.customers: Dict[int, CustomerSchema] = {}
        self._next_id = 1
        self._load_mock_data()

    def _load_mock_data(self):
        """Load mock customer data."""
        mock_customers = [
            {
                "first_name": "John",
                "last_name": "Doe",
                "email": "john.doe@example.com",
                "phone": "+1-555-0101",
                "address": "123 Main St",
                "city": "New York",
                "state": "NY",
                "zip_code": "10001",
                "country": "USA",
            },
            {
                "first_name": "Jane",
                "last_name": "Smith",
                "email": "jane.smith@example.com",
                "phone": "+1-555-0102",
                "address": "456 Oak Ave",
                "city": "Los Angeles",
                "state": "CA",
                "zip_code": "90001",
                "country": "USA",
            },
            {
                "first_name": "Robert",
                "last_name": "Johnson",
                "email": "robert.johnson@example.com",
                "phone": "+1-555-0103",
                "address": "789 Pine Rd",
                "city": "Chicago",
                "state": "IL",
                "zip_code": "60601",
                "country": "USA",
            },
            {
                "first_name": "Emily",
                "last_name": "Williams",
                "email": "emily.williams@example.com",
                "phone": "+1-555-0104",
                "address": "321 Elm St",
                "city": "Houston",
                "state": "TX",
                "zip_code": "77001",
                "country": "USA",
            },
            {
                "first_name": "Michael",
                "last_name": "Brown",
                "email": "michael.brown@example.com",
                "phone": "+1-555-0105",
                "address": "654 Maple Dr",
                "city": "Phoenix",
                "state": "AZ",
                "zip_code": "85001",
                "country": "USA",
            },
        ]

        now = datetime.utcnow()
        for customer_data in mock_customers:
            customer = CustomerSchema(
                customer_id=self._next_id,
                created_at=now,
                updated_at=now,
                **customer_data,
            )
            self.customers[self._next_id] = customer
            self._next_id += 1

    def get_all_customers(self) -> List[CustomerSchema]:
        """Retrieve all customers."""
        return list(self.customers.values())

    def get_customer_by_id(self, customer_id: int) -> Optional[CustomerSchema]:
        """Retrieve a customer by ID."""
        return self.customers.get(customer_id)

    def create_customer(self, customer_data: CustomerCreate) -> CustomerSchema:
        """Create a new customer."""
        now = datetime.utcnow()
        customer = CustomerSchema(
            customer_id=self._next_id,
            created_at=now,
            updated_at=now,
            **customer_data.dict(),
        )
        self.customers[self._next_id] = customer
        self._next_id += 1
        return customer

    def update_customer(self, customer_id: int, customer_data: CustomerUpdate) -> Optional[CustomerSchema]:
        """Update an existing customer."""
        if customer_id not in self.customers:
            return None

        customer = self.customers[customer_id]
        update_data = customer_data.dict(exclude_unset=True)
        update_data["updated_at"] = datetime.utcnow()

        for field, value in update_data.items():
            setattr(customer, field, value)

        return customer

    def delete_customer(self, customer_id: int) -> bool:
        """Delete a customer by ID."""
        if customer_id in self.customers:
            del self.customers[customer_id]
            return True
        return False

    def get_customers_by_city(self, city: str) -> List[CustomerSchema]:
        """Get all customers from a specific city."""
        return [c for c in self.customers.values() if c.city.lower() == city.lower()]

    def get_customers_by_state(self, state: str) -> List[CustomerSchema]:
        """Get all customers from a specific state."""
        return [c for c in self.customers.values() if c.state.lower() == state.lower()]

    def search_customers(self, search_term: str) -> List[CustomerSchema]:
        """Search customers by name or email."""
        search_term = search_term.lower()
        results = []
        for customer in self.customers.values():
            if (
                search_term in customer.first_name.lower()
                or search_term in customer.last_name.lower()
                or search_term in customer.email.lower()
            ):
                results.append(customer)
        return results

    def clear(self):
        """Clear all customers from the database."""
        self.customers.clear()
        self._next_id = 1

    def get_customer_count(self) -> int:
        """Get total number of customers."""
        return len(self.customers)


# Global database instance
db = MockDatabase()
