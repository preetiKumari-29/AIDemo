"""
Pydantic schemas for request validation and response serialization.

Separate from the SQLAlchemy ORM model (models.py) to follow the
repository pattern and keep validation logic independent of storage.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, EmailStr, ConfigDict


# ---------------------------------------------------------------------------
# Shared base
# ---------------------------------------------------------------------------
class CustomerBase(BaseModel):
    """Fields shared by create and update operations."""

    first_name: str = Field(..., min_length=1, max_length=100, examples=["Jane"])
    last_name: str = Field(..., min_length=1, max_length=100, examples=["Doe"])
    email: EmailStr = Field(..., examples=["jane.doe@example.com"])
    phone: str = Field(..., min_length=7, max_length=20, examples=["+1-555-0100"])
    address: str = Field(..., min_length=1, max_length=200, examples=["123 Main St"])
    city: str = Field(..., min_length=1, max_length=50, examples=["New York"])
    state: str = Field(..., min_length=2, max_length=50, examples=["NY"])
    zip_code: str = Field(..., min_length=3, max_length=20, examples=["10001"])
    country: str = Field(default="USA", max_length=50, examples=["USA"])


# ---------------------------------------------------------------------------
# Create
# ---------------------------------------------------------------------------
class CustomerCreate(CustomerBase):
    """Request body for POST /customers."""


# ---------------------------------------------------------------------------
# Update  (all fields optional for PATCH-style partial updates via PUT)
# ---------------------------------------------------------------------------
class CustomerUpdate(BaseModel):
    """Request body for PUT /customers/{id} — every field is optional."""

    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, min_length=7, max_length=20)
    address: Optional[str] = Field(None, min_length=1, max_length=200)
    city: Optional[str] = Field(None, min_length=1, max_length=50)
    state: Optional[str] = Field(None, min_length=2, max_length=50)
    zip_code: Optional[str] = Field(None, min_length=3, max_length=20)
    country: Optional[str] = Field(None, max_length=50)


# ---------------------------------------------------------------------------
# Read / Response
# ---------------------------------------------------------------------------
class CustomerRead(CustomerBase):
    """Response schema — includes database-generated fields."""

    customer_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------------------
# Paginated list response
# ---------------------------------------------------------------------------
class PaginatedCustomerResponse(BaseModel):
    """Generic paginated wrapper returned by list endpoints."""

    total: int = Field(..., description="Total matching records in the database")
    page: int = Field(..., description="Current page (1-based)")
    per_page: int = Field(..., description="Records per page")
    items: list[CustomerRead]
