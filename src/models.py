"""
Pydantic models for request/response validation.
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime


class CustomerBase(BaseModel):
    """Base customer model with common fields."""
    first_name: str = Field(..., min_length=1, max_length=100, description="Customer's first name")
    last_name: str = Field(..., min_length=1, max_length=100, description="Customer's last name")
    email: EmailStr = Field(..., description="Customer's email address")
    phone: str = Field(..., min_length=7, max_length=20, description="Customer's phone number")
    address: str = Field(..., min_length=1, max_length=200, description="Customer's address")
    city: str = Field(..., min_length=1, max_length=50, description="Customer's city")
    state: str = Field(..., min_length=2, max_length=50, description="Customer's state/province")
    zip_code: str = Field(..., min_length=3, max_length=20, description="Customer's postal code")
    country: str = Field(default="USA", max_length=50, description="Customer's country")


class CustomerCreate(CustomerBase):
    """Model for creating a new customer."""
    pass


class CustomerUpdate(BaseModel):
    """Model for updating customer details."""
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, min_length=7, max_length=20)
    address: Optional[str] = Field(None, min_length=1, max_length=200)
    city: Optional[str] = Field(None, min_length=1, max_length=50)
    state: Optional[str] = Field(None, min_length=2, max_length=50)
    zip_code: Optional[str] = Field(None, min_length=3, max_length=20)
    country: Optional[str] = Field(None, max_length=50)


class Customer(CustomerBase):
    """Customer model with database fields."""
    customer_id: int = Field(..., description="Unique customer identifier")
    created_at: datetime = Field(..., description="Timestamp when customer was created")
    updated_at: datetime = Field(..., description="Timestamp when customer was last updated")

    class Config:
        from_attributes = True


class CustomerResponse(Customer):
    """Response model for customer endpoints."""
    pass


class PaginatedResponse(BaseModel):
    """Paginated response model."""
    total: int = Field(..., description="Total number of records")
    items: list = Field(default_factory=list, description="List of items")
    page: int = Field(default=1, description="Current page number")
    per_page: int = Field(default=10, description="Items per page")
