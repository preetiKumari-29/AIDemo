"""
Customer API endpoints — Version 2.

All routes are mounted under the prefix defined in ``config.py``
(default: ``/api/v2``).
"""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from typing import Optional

from ..database import get_db
from ..schemas import CustomerCreate, CustomerRead, CustomerUpdate, PaginatedCustomerResponse
from .. import crud

router = APIRouter(prefix="/customers", tags=["customers"])


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------
def _page(skip: int, limit: int) -> int:
    """Convert skip/limit to a 1-based page number."""
    return skip // limit + 1 if limit else 1


# ---------------------------------------------------------------------------
# POST /customers/
# ---------------------------------------------------------------------------
@router.post(
    "/",
    response_model=CustomerRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new customer",
    response_description="The created customer record",
)
def create_customer(
    payload: CustomerCreate,
    db: Session = Depends(get_db),
):
    """
    Create a new customer and persist it to the database.

    - **email** must be unique across all customers.
    - All fields except **country** are required.
    """
    try:
        return crud.create_customer(db, payload)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A customer with email '{payload.email}' already exists.",
        )


# ---------------------------------------------------------------------------
# GET /customers/
# ---------------------------------------------------------------------------
@router.get(
    "/",
    response_model=PaginatedCustomerResponse,
    summary="List customers",
    response_description="Paginated list of customers",
)
def list_customers(
    skip: int = Query(0, ge=0, description="Records to skip"),
    limit: int = Query(10, ge=1, le=100, description="Page size (max 100)"),
    city: Optional[str] = Query(None, description="Filter by city"),
    state: Optional[str] = Query(None, description="Filter by state"),
    search: Optional[str] = Query(None, description="Search first name, last name or email"),
    db: Session = Depends(get_db),
):
    """
    Retrieve customers with optional filtering and pagination.

    Filters are mutually exclusive and evaluated in order: **search** →
    **city** → **state** → all customers.
    """
    if search:
        items, total = crud.search_customers(db, search, skip, limit)
    elif city:
        items, total = crud.get_customers_by_city(db, city, skip, limit)
    elif state:
        items, total = crud.get_customers_by_state(db, state, skip, limit)
    else:
        items, total = crud.get_all_customers(db, skip, limit)

    return PaginatedCustomerResponse(
        total=total,
        page=_page(skip, limit),
        per_page=limit,
        items=items,
    )


# ---------------------------------------------------------------------------
# GET /customers/{customer_id}
# ---------------------------------------------------------------------------
@router.get(
    "/{customer_id}",
    response_model=CustomerRead,
    summary="Get a customer by ID",
    response_description="Customer record",
)
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    """Retrieve a single customer by their unique ID."""
    customer = crud.get_customer(db, customer_id)
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer {customer_id} not found.",
        )
    return customer


# ---------------------------------------------------------------------------
# PUT /customers/{customer_id}
# ---------------------------------------------------------------------------
@router.put(
    "/{customer_id}",
    response_model=CustomerRead,
    summary="Update a customer",
    response_description="Updated customer record",
)
def update_customer(
    customer_id: int,
    payload: CustomerUpdate,
    db: Session = Depends(get_db),
):
    """
    Partially update a customer.  Only supplied fields are changed.

    - Supplying a **email** that belongs to another customer returns **409**.
    """
    try:
        customer = crud.update_customer(db, customer_id, payload)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The provided email is already in use by another customer.",
        )

    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer {customer_id} not found.",
        )
    return customer


# ---------------------------------------------------------------------------
# DELETE /customers/{customer_id}
# ---------------------------------------------------------------------------
@router.delete(
    "/{customer_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a customer",
)
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    """Permanently remove a customer record from the database."""
    deleted = crud.delete_customer(db, customer_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer {customer_id} not found.",
        )


# ---------------------------------------------------------------------------
# GET /customers/stats/count
# ---------------------------------------------------------------------------
@router.get(
    "/stats/count",
    summary="Total customer count",
    response_description="Number of customers in the database",
)
def customer_count(db: Session = Depends(get_db)):
    """Return the total number of customers currently stored."""
    return {"count": crud.get_customer_count(db)}
