"""
Unit tests for v2/src/crud.py

Each test receives an isolated in-memory SQLite session via the ``db``
fixture defined in conftest.py — no real database file is touched.
"""
import pytest
from sqlalchemy.exc import IntegrityError

from v2.src import crud
from v2.src.schemas import CustomerCreate, CustomerUpdate
from tests.conftest import SAMPLE_CUSTOMERS  # noqa: F401 – used via seeded_db


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _make(overrides: dict | None = None) -> CustomerCreate:
    """Return a valid ``CustomerCreate`` with optional field overrides."""
    base = {
        "first_name": "Test",
        "last_name": "User",
        "email": "test.user@example.com",
        "phone": "+1-555-0000",
        "address": "1 Test Lane",
        "city": "Testville",
        "state": "TX",
        "zip_code": "75001",
        "country": "USA",
    }
    if overrides:
        base.update(overrides)
    return CustomerCreate(**base)


# ===========================================================================
# CREATE
# ===========================================================================
class TestCreateCustomer:
    def test_create_returns_customer_with_id(self, db):
        customer = crud.create_customer(db, _make())
        assert customer.customer_id is not None
        assert customer.customer_id > 0

    def test_create_persists_all_fields(self, db):
        payload = _make()
        customer = crud.create_customer(db, payload)
        assert customer.first_name == payload.first_name
        assert customer.last_name == payload.last_name
        assert customer.email == payload.email
        assert customer.phone == payload.phone
        assert customer.city == payload.city
        assert customer.state == payload.state
        assert customer.country == payload.country

    def test_create_sets_timestamps(self, db):
        customer = crud.create_customer(db, _make())
        assert customer.created_at is not None
        assert customer.updated_at is not None

    def test_create_duplicate_email_raises(self, db):
        crud.create_customer(db, _make())
        with pytest.raises(IntegrityError):
            crud.create_customer(db, _make())  # same email

    def test_create_multiple_unique_customers(self, db):
        for i, data in enumerate(SAMPLE_CUSTOMERS):
            c = crud.create_customer(db, CustomerCreate(**data))
            assert c.customer_id == i + 1


# ===========================================================================
# READ — single
# ===========================================================================
class TestGetCustomer:
    def test_get_existing_customer(self, db):
        created = crud.create_customer(db, _make())
        fetched = crud.get_customer(db, created.customer_id)
        assert fetched is not None
        assert fetched.customer_id == created.customer_id

    def test_get_nonexistent_returns_none(self, db):
        assert crud.get_customer(db, 9999) is None

    def test_get_by_email_existing(self, db):
        created = crud.create_customer(db, _make())
        fetched = crud.get_customer_by_email(db, created.email)
        assert fetched is not None
        assert fetched.email == created.email

    def test_get_by_email_case_insensitive(self, db):
        crud.create_customer(db, _make())
        fetched = crud.get_customer_by_email(db, "TEST.USER@EXAMPLE.COM")
        assert fetched is not None

    def test_get_by_email_nonexistent_returns_none(self, db):
        assert crud.get_customer_by_email(db, "nobody@nowhere.com") is None


# ===========================================================================
# READ — collection
# ===========================================================================
class TestGetAllCustomers:
    def test_empty_database_returns_zero(self, db):
        items, total = crud.get_all_customers(db)
        assert items == []
        assert total == 0

    def test_returns_all_seeded_rows(self, seeded_db):
        items, total = crud.get_all_customers(seeded_db, skip=0, limit=100)
        assert total == len(SAMPLE_CUSTOMERS)
        assert len(items) == len(SAMPLE_CUSTOMERS)

    def test_pagination_skip(self, seeded_db):
        items, total = crud.get_all_customers(seeded_db, skip=1, limit=10)
        assert total == len(SAMPLE_CUSTOMERS)
        assert len(items) == len(SAMPLE_CUSTOMERS) - 1

    def test_pagination_limit(self, seeded_db):
        items, total = crud.get_all_customers(seeded_db, skip=0, limit=1)
        assert total == len(SAMPLE_CUSTOMERS)
        assert len(items) == 1

    def test_ordered_by_id(self, seeded_db):
        items, _ = crud.get_all_customers(seeded_db, skip=0, limit=100)
        ids = [c.customer_id for c in items]
        assert ids == sorted(ids)


class TestGetCustomersByCity:
    def test_filter_by_city(self, seeded_db):
        items, total = crud.get_customers_by_city(seeded_db, "New York")
        assert total == 1
        assert items[0].city == "New York"

    def test_city_case_insensitive(self, seeded_db):
        items, total = crud.get_customers_by_city(seeded_db, "new york")
        assert total == 1

    def test_city_no_match_returns_empty(self, seeded_db):
        items, total = crud.get_customers_by_city(seeded_db, "Atlantis")
        assert total == 0
        assert items == []


class TestGetCustomersByState:
    def test_filter_by_state(self, seeded_db):
        items, total = crud.get_customers_by_state(seeded_db, "NY")
        assert total == 1
        assert items[0].state == "NY"

    def test_state_case_insensitive(self, seeded_db):
        items, total = crud.get_customers_by_state(seeded_db, "ny")
        assert total == 1

    def test_state_no_match_returns_empty(self, seeded_db):
        items, total = crud.get_customers_by_state(seeded_db, "ZZ")
        assert total == 0


class TestSearchCustomers:
    def test_search_by_first_name(self, seeded_db):
        items, total = crud.search_customers(seeded_db, "Alice")
        assert total == 1
        assert items[0].first_name == "Alice"

    def test_search_by_last_name(self, seeded_db):
        items, total = crud.search_customers(seeded_db, "Baker")
        assert total == 1
        assert items[0].last_name == "Baker"

    def test_search_by_email(self, seeded_db):
        items, total = crud.search_customers(seeded_db, "carol.clark")
        assert total == 1

    def test_search_case_insensitive(self, seeded_db):
        items, total = crud.search_customers(seeded_db, "ALICE")
        assert total == 1

    def test_search_no_match(self, seeded_db):
        items, total = crud.search_customers(seeded_db, "zzznomatch")
        assert total == 0
        assert items == []

    def test_search_partial_match(self, seeded_db):
        # "an" matches "Anderson" and "Clark" — at least 1 result expected
        items, total = crud.search_customers(seeded_db, "an")
        assert total >= 1


# ===========================================================================
# UPDATE
# ===========================================================================
class TestUpdateCustomer:
    def test_update_single_field(self, db):
        customer = crud.create_customer(db, _make())
        updated = crud.update_customer(db, customer.customer_id, CustomerUpdate(city="Dallas"))
        assert updated.city == "Dallas"
        assert updated.first_name == customer.first_name  # unchanged

    def test_update_multiple_fields(self, db):
        customer = crud.create_customer(db, _make())
        updated = crud.update_customer(
            db,
            customer.customer_id,
            CustomerUpdate(first_name="Updated", last_name="Name", state="FL"),
        )
        assert updated.first_name == "Updated"
        assert updated.last_name == "Name"
        assert updated.state == "FL"

    def test_update_nonexistent_returns_none(self, db):
        result = crud.update_customer(db, 9999, CustomerUpdate(city="Nowhere"))
        assert result is None

    def test_update_preserves_untouched_fields(self, db):
        payload = _make()
        customer = crud.create_customer(db, payload)
        crud.update_customer(db, customer.customer_id, CustomerUpdate(zip_code="99999"))
        refreshed = crud.get_customer(db, customer.customer_id)
        assert refreshed.email == payload.email
        assert refreshed.phone == payload.phone

    def test_update_email_conflict_raises(self, db):
        c1 = crud.create_customer(db, _make({"email": "c1@example.com"}))
        crud.create_customer(db, _make({"email": "c2@example.com"}))
        with pytest.raises(IntegrityError):
            crud.update_customer(db, c1.customer_id, CustomerUpdate(email="c2@example.com"))


# ===========================================================================
# DELETE
# ===========================================================================
class TestDeleteCustomer:
    def test_delete_existing_returns_true(self, db):
        customer = crud.create_customer(db, _make())
        assert crud.delete_customer(db, customer.customer_id) is True

    def test_deleted_customer_not_found(self, db):
        customer = crud.create_customer(db, _make())
        crud.delete_customer(db, customer.customer_id)
        assert crud.get_customer(db, customer.customer_id) is None

    def test_delete_nonexistent_returns_false(self, db):
        assert crud.delete_customer(db, 9999) is False

    def test_delete_reduces_count(self, seeded_db):
        initial_count = crud.get_customer_count(seeded_db)
        first = crud.get_all_customers(seeded_db, skip=0, limit=1)[0][0]
        crud.delete_customer(seeded_db, first.customer_id)
        assert crud.get_customer_count(seeded_db) == initial_count - 1


# ===========================================================================
# AGGREGATE
# ===========================================================================
class TestCustomerCount:
    def test_count_empty_db(self, db):
        assert crud.get_customer_count(db) == 0

    def test_count_after_inserts(self, seeded_db):
        assert crud.get_customer_count(seeded_db) == len(SAMPLE_CUSTOMERS)

    def test_count_after_delete(self, seeded_db):
        first = crud.get_all_customers(seeded_db, skip=0, limit=1)[0][0]
        crud.delete_customer(seeded_db, first.customer_id)
        assert crud.get_customer_count(seeded_db) == len(SAMPLE_CUSTOMERS) - 1
