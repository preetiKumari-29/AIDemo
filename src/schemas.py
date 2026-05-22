"""
Database schemas for customer details storage.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class CustomerSchema:
    """Schema for customer data storage."""
    customer_id: int
    first_name: str
    last_name: str
    email: str
    phone: str
    address: str
    city: str
    state: str
    zip_code: str
    country: str
    created_at: datetime
    updated_at: datetime

    def to_dict(self):
        """Convert schema to dictionary."""
        return {
            "customer_id": self.customer_id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "email": self.email,
            "phone": self.phone,
            "address": self.address,
            "city": self.city,
            "state": self.state,
            "zip_code": self.zip_code,
            "country": self.country,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict):
        """Create schema from dictionary."""
        return cls(**data)
