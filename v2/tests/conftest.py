"""
Shared pytest fixtures for the V2 test suite.

An in-memory SQLite database is created fresh for every test function,
so tests are fully isolated and never touch the real database file.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from v2.src.database import Base, get_db
from v2.src.main import app
from v2.src.schemas import CustomerCreate

# ---------------------------------------------------------------------------
# In-memory SQLite engine (one per test session, tables recreated per test)
#
# StaticPool forces SQLAlchemy to reuse one single connection for the entire
# engine lifetime.  This is required for SQLite :memory: databases so that
# Base.metadata.create_all() and the session see the SAME in-memory DB.
# ---------------------------------------------------------------------------
TEST_DATABASE_URL = "sqlite:///:memory:"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------
@pytest.fixture()
def db() -> Session:
    """
    Yield a fresh database session backed by an in-memory SQLite database.

    Tables are created before the test and dropped afterwards.
    """
    Base.metadata.create_all(bind=test_engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture()
def client(db: Session) -> TestClient:
    """
    Yield a ``TestClient`` wired to the in-memory test database.

    The ``get_db`` dependency is overridden so API routes hit the same
    isolated session used by the test.
    """
    def override_get_db():
        try:
            yield db
        finally:
            pass  # session lifecycle managed by the `db` fixture

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Sample data helpers
# ---------------------------------------------------------------------------
SAMPLE_CUSTOMERS: list[dict] = [
    {
        "first_name": "Alice",
        "last_name": "Anderson",
        "email": "alice.anderson@example.com",
        "phone": "+1-555-1001",
        "address": "10 Elm Street",
        "city": "New York",
        "state": "NY",
        "zip_code": "10001",
        "country": "USA",
    },
    {
        "first_name": "Bob",
        "last_name": "Baker",
        "email": "bob.baker@example.com",
        "phone": "+1-555-1002",
        "address": "20 Oak Avenue",
        "city": "Los Angeles",
        "state": "CA",
        "zip_code": "90001",
        "country": "USA",
    },
    {
        "first_name": "Carol",
        "last_name": "Clark",
        "email": "carol.clark@example.com",
        "phone": "+1-555-1003",
        "address": "30 Pine Road",
        "city": "Chicago",
        "state": "IL",
        "zip_code": "60601",
        "country": "USA",
    },
]


@pytest.fixture()
def sample_payload() -> dict:
    """Return a single valid customer payload."""
    return SAMPLE_CUSTOMERS[0].copy()


@pytest.fixture()
def seeded_db(db: Session) -> Session:
    """
    Yield a session that already contains :data:`SAMPLE_CUSTOMERS`.

    Use this fixture when you need pre-existing rows without caring which
    specific IDs they have.
    """
    from v2.src import crud

    for data in SAMPLE_CUSTOMERS:
        crud.create_customer(db, CustomerCreate(**data))
    return db
