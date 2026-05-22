"""
CRUD operations for the Customer resource.

All functions accept a SQLAlchemy ``Session`` so they are fully
testable in isolation using an in-memory SQLite database.
"""
from typing import Optional
from sqlalchemy import or_, func
from sqlalchemy.orm import Session

from .models import Customer
from .schemas import CustomerCreate, CustomerUpdate


# ---------------------------------------------------------------------------
# Create
# ---------------------------------------------------------------------------
def create_customer(db: Session, data: CustomerCreate) -> Customer:
    """
    Insert a new customer row and return the persisted ORM object.

    Args:
        db:   Active database session.
        data: Validated creation payload.

    Returns:
        The newly created :class:`Customer` ORM instance.

    Raises:
        sqlalchemy.exc.IntegrityError: If the email already exists.
    """
    customer = Customer(**data.model_dump())
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


# ---------------------------------------------------------------------------
# Read — single
# ---------------------------------------------------------------------------
def get_customer(db: Session, customer_id: int) -> Optional[Customer]:
    """
    Fetch a single customer by primary key.

    Args:
        db:          Active database session.
        customer_id: Primary key of the customer.

    Returns:
        :class:`Customer` if found, ``None`` otherwise.
    """
    return db.get(Customer, customer_id)


def get_customer_by_email(db: Session, email: str) -> Optional[Customer]:
    """
    Fetch a single customer by email address (case-insensitive).

    Args:
        db:    Active database session.
        email: Email address to look up.

    Returns:
        :class:`Customer` if found, ``None`` otherwise.
    """
    return (
        db.query(Customer)
        .filter(func.lower(Customer.email) == email.lower())
        .first()
    )


# ---------------------------------------------------------------------------
# Read — collection
# ---------------------------------------------------------------------------
def get_all_customers(
    db: Session,
    skip: int = 0,
    limit: int = 10,
) -> tuple[list[Customer], int]:
    """
    Return a paginated list of all customers plus the total count.

    Args:
        db:    Active database session.
        skip:  Number of rows to skip (offset).
        limit: Maximum rows to return.

    Returns:
        Tuple of ``(items, total)``.
    """
    total = db.query(func.count(Customer.customer_id)).scalar()
    items = (
        db.query(Customer)
        .order_by(Customer.customer_id)
        .offset(skip)
        .limit(limit)
        .all()
    )
    return items, total


def get_customers_by_city(
    db: Session,
    city: str,
    skip: int = 0,
    limit: int = 10,
) -> tuple[list[Customer], int]:
    """
    Return customers filtered by city (case-insensitive).

    Args:
        db:    Active database session.
        city:  City name to filter on.
        skip:  Offset for pagination.
        limit: Page size.

    Returns:
        Tuple of ``(items, total)``.
    """
    q = db.query(Customer).filter(func.lower(Customer.city) == city.lower())
    total = q.count()
    items = q.order_by(Customer.customer_id).offset(skip).limit(limit).all()
    return items, total


def get_customers_by_state(
    db: Session,
    state: str,
    skip: int = 0,
    limit: int = 10,
) -> tuple[list[Customer], int]:
    """
    Return customers filtered by state (case-insensitive).

    Args:
        db:    Active database session.
        state: State/province to filter on.
        skip:  Offset for pagination.
        limit: Page size.

    Returns:
        Tuple of ``(items, total)``.
    """
    q = db.query(Customer).filter(func.lower(Customer.state) == state.lower())
    total = q.count()
    items = q.order_by(Customer.customer_id).offset(skip).limit(limit).all()
    return items, total


def search_customers(
    db: Session,
    term: str,
    skip: int = 0,
    limit: int = 10,
) -> tuple[list[Customer], int]:
    """
    Full-text search across first name, last name, and email.

    Args:
        db:    Active database session.
        term:  Search term (case-insensitive substring match).
        skip:  Offset for pagination.
        limit: Page size.

    Returns:
        Tuple of ``(items, total)``.
    """
    pattern = f"%{term.lower()}%"
    q = db.query(Customer).filter(
        or_(
            func.lower(Customer.first_name).like(pattern),
            func.lower(Customer.last_name).like(pattern),
            func.lower(Customer.email).like(pattern),
        )
    )
    total = q.count()
    items = q.order_by(Customer.customer_id).offset(skip).limit(limit).all()
    return items, total


# ---------------------------------------------------------------------------
# Update
# ---------------------------------------------------------------------------
def update_customer(
    db: Session,
    customer_id: int,
    data: CustomerUpdate,
) -> Optional[Customer]:
    """
    Apply a partial update to an existing customer.

    Only fields that are explicitly provided (non-``None``) are written.

    Args:
        db:          Active database session.
        customer_id: Primary key of the customer to update.
        data:        Validated update payload.

    Returns:
        Updated :class:`Customer` if found, ``None`` otherwise.

    Raises:
        sqlalchemy.exc.IntegrityError: If the new email conflicts with an existing one.
    """
    customer = db.get(Customer, customer_id)
    if not customer:
        return None

    update_values = data.model_dump(exclude_none=True)
    for field, value in update_values.items():
        setattr(customer, field, value)

    db.commit()
    db.refresh(customer)
    return customer


# ---------------------------------------------------------------------------
# Delete
# ---------------------------------------------------------------------------
def delete_customer(db: Session, customer_id: int) -> bool:
    """
    Delete a customer by primary key.

    Args:
        db:          Active database session.
        customer_id: Primary key of the customer to delete.

    Returns:
        ``True`` if deleted, ``False`` if the customer was not found.
    """
    customer = db.get(Customer, customer_id)
    if not customer:
        return False

    db.delete(customer)
    db.commit()
    return True


# ---------------------------------------------------------------------------
# Aggregate
# ---------------------------------------------------------------------------
def get_customer_count(db: Session) -> int:
    """Return the total number of customers in the database."""
    return db.query(func.count(Customer.customer_id)).scalar()
