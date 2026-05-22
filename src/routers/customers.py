"""
Customer API endpoints.
"""
from fastapi import APIRouter, HTTPException, status, Query
from typing import List, Optional
from ..models import CustomerCreate, CustomerUpdate, Customer, PaginatedResponse
from ..crud import CustomerCRUD

router = APIRouter(prefix="/api/customers", tags=["customers"])


@router.post("/", response_model=Customer, status_code=status.HTTP_201_CREATED)
def create_customer(customer: CustomerCreate):
    """
    Create a new customer.

    **Args:**
    - customer: Customer data to create

    **Returns:**
    - Created customer with ID and timestamps
    """
    return CustomerCRUD.create_customer(customer)


@router.get("/", response_model=PaginatedResponse)
def list_customers(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    city: Optional[str] = Query(None),
    state: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
):
    """
    List all customers with optional filtering.

    **Query Parameters:**
    - skip: Number of records to skip (default: 0)
    - limit: Maximum number of records to return (default: 10, max: 100)
    - city: Filter by city
    - state: Filter by state
    - search: Search by name or email

    **Returns:**
    - Paginated list of customers
    """
    if search:
        customers = CustomerCRUD.search_customers(search)
    elif city:
        customers = CustomerCRUD.get_customers_by_city(city)
    elif state:
        customers = CustomerCRUD.get_customers_by_state(state)
    else:
        customers = CustomerCRUD.get_all_customers()

    total = len(customers)
    items = customers[skip : skip + limit]

    return PaginatedResponse(
        total=total,
        items=items,
        page=skip // limit + 1,
        per_page=limit,
    )


@router.get("/{customer_id}", response_model=Customer)
def get_customer(customer_id: int):
    """
    Retrieve a specific customer by ID.

    **Args:**
    - customer_id: Customer ID

    **Returns:**
    - Customer details

    **Raises:**
    - 404: Customer not found
    """
    customer = CustomerCRUD.get_customer(customer_id)
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer with ID {customer_id} not found",
        )
    return customer


@router.put("/{customer_id}", response_model=Customer)
def update_customer(customer_id: int, customer: CustomerUpdate):
    """
    Update a customer's information.

    **Args:**
    - customer_id: Customer ID
    - customer: Updated customer data

    **Returns:**
    - Updated customer details

    **Raises:**
    - 404: Customer not found
    """
    updated_customer = CustomerCRUD.update_customer(customer_id, customer)
    if not updated_customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer with ID {customer_id} not found",
        )
    return updated_customer


@router.delete("/{customer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_customer(customer_id: int):
    """
    Delete a customer.

    **Args:**
    - customer_id: Customer ID

    **Returns:**
    - No content (204)

    **Raises:**
    - 404: Customer not found
    """
    success = CustomerCRUD.delete_customer(customer_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer with ID {customer_id} not found",
        )
    return None


@router.get("/stats/count", response_model=dict)
def get_customer_stats():
    """
    Get customer statistics.

    **Returns:**
    - Customer count and other stats
    """
    return {
        "total_customers": CustomerCRUD.get_customer_count(),
    }
