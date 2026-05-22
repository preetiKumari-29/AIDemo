"""
CRUD operations for customer management.
"""
from typing import List, Optional
from .database import db
from .models import CustomerCreate, CustomerUpdate, Customer
from .schemas import CustomerSchema


class CustomerCRUD:
    """CRUD operations for customers."""

    @staticmethod
    def create_customer(customer_data: CustomerCreate) -> Customer:
        """
        Create a new customer.

        Args:
            customer_data: Customer creation data

        Returns:
            Created customer
        """
        customer = db.create_customer(customer_data)
        return Customer(**customer.to_dict())

    @staticmethod
    def get_customer(customer_id: int) -> Optional[Customer]:
        """
        Retrieve a customer by ID.

        Args:
            customer_id: Customer ID

        Returns:
            Customer if found, None otherwise
        """
        customer = db.get_customer_by_id(customer_id)
        if not customer:
            return None
        return Customer(**customer.to_dict())

    @staticmethod
    def get_all_customers() -> List[Customer]:
        """
        Retrieve all customers.

        Returns:
            List of all customers
        """
        customers = db.get_all_customers()
        return [Customer(**c.to_dict()) for c in customers]

    @staticmethod
    def update_customer(customer_id: int, customer_data: CustomerUpdate) -> Optional[Customer]:
        """
        Update an existing customer.

        Args:
            customer_id: Customer ID
            customer_data: Updated customer data

        Returns:
            Updated customer if found, None otherwise
        """
        customer = db.update_customer(customer_id, customer_data)
        if not customer:
            return None
        return Customer(**customer.to_dict())

    @staticmethod
    def delete_customer(customer_id: int) -> bool:
        """
        Delete a customer by ID.

        Args:
            customer_id: Customer ID

        Returns:
            True if deleted, False if not found
        """
        return db.delete_customer(customer_id)

    @staticmethod
    def get_customers_by_city(city: str) -> List[Customer]:
        """
        Get all customers from a specific city.

        Args:
            city: City name

        Returns:
            List of customers in the city
        """
        customers = db.get_customers_by_city(city)
        return [Customer(**c.to_dict()) for c in customers]

    @staticmethod
    def get_customers_by_state(state: str) -> List[Customer]:
        """
        Get all customers from a specific state.

        Args:
            state: State name or code

        Returns:
            List of customers in the state
        """
        customers = db.get_customers_by_state(state)
        return [Customer(**c.to_dict()) for c in customers]

    @staticmethod
    def search_customers(search_term: str) -> List[Customer]:
        """
        Search customers by name or email.

        Args:
            search_term: Search term

        Returns:
            List of matching customers
        """
        customers = db.search_customers(search_term)
        return [Customer(**c.to_dict()) for c in customers]

    @staticmethod
    def get_customer_count() -> int:
        """
        Get total number of customers.

        Returns:
            Total customer count
        """
        return db.get_customer_count()
