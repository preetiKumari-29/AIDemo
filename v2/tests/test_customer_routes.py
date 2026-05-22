"""
Integration tests for the Customer API routes — Version 2.

Uses FastAPI's ``TestClient`` with the ``client`` fixture from conftest.py,
which wires in an isolated in-memory SQLite session per test.
"""
import pytest

BASE = "/api/v2/customers"

# ---------------------------------------------------------------------------
# Fixtures / helpers
# ---------------------------------------------------------------------------
VALID_PAYLOAD = {
    "first_name": "Diana",
    "last_name": "Prince",
    "email": "diana.prince@example.com",
    "phone": "+1-555-2001",
    "address": "1 Themyscira Way",
    "city": "Washington",
    "state": "DC",
    "zip_code": "20001",
    "country": "USA",
}


def _create(client, overrides: dict | None = None) -> dict:
    """POST a customer and return the JSON body (asserts 201)."""
    payload = {**VALID_PAYLOAD, **(overrides or {})}
    resp = client.post(f"{BASE}/", json=payload)
    assert resp.status_code == 201, resp.text
    return resp.json()


# ===========================================================================
# Root / health
# ===========================================================================
class TestRootEndpoints:
    def test_root_returns_200(self, client):
        resp = client.get("/")
        assert resp.status_code == 200
        assert "version" in resp.json()

    def test_health_check(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "healthy"


# ===========================================================================
# POST /customers/
# ===========================================================================
class TestCreateCustomer:
    def test_create_success_returns_201(self, client):
        resp = client.post(f"{BASE}/", json=VALID_PAYLOAD)
        assert resp.status_code == 201

    def test_create_response_contains_id_and_timestamps(self, client):
        body = _create(client)
        assert "customer_id" in body
        assert "created_at" in body
        assert "updated_at" in body

    def test_create_response_reflects_payload(self, client):
        body = _create(client)
        assert body["first_name"] == VALID_PAYLOAD["first_name"]
        assert body["email"] == VALID_PAYLOAD["email"]
        assert body["city"] == VALID_PAYLOAD["city"]

    def test_create_duplicate_email_returns_409(self, client):
        _create(client)
        resp = client.post(f"{BASE}/", json=VALID_PAYLOAD)
        assert resp.status_code == 409

    def test_create_missing_required_field_returns_422(self, client):
        payload = {k: v for k, v in VALID_PAYLOAD.items() if k != "email"}
        resp = client.post(f"{BASE}/", json=payload)
        assert resp.status_code == 422

    def test_create_invalid_email_returns_422(self, client):
        payload = {**VALID_PAYLOAD, "email": "not-an-email"}
        resp = client.post(f"{BASE}/", json=payload)
        assert resp.status_code == 422

    def test_create_short_first_name_returns_422(self, client):
        resp = client.post(f"{BASE}/", json={**VALID_PAYLOAD, "first_name": ""})
        assert resp.status_code == 422

    def test_create_default_country_is_usa(self, client):
        payload = {k: v for k, v in VALID_PAYLOAD.items() if k != "country"}
        resp = client.post(f"{BASE}/", json=payload)
        assert resp.status_code == 201
        assert resp.json()["country"] == "USA"


# ===========================================================================
# GET /customers/
# ===========================================================================
class TestListCustomers:
    def test_list_empty_db_returns_zero_total(self, client):
        resp = client.get(f"{BASE}/")
        assert resp.status_code == 200
        body = resp.json()
        assert body["total"] == 0
        assert body["items"] == []

    def test_list_returns_created_customer(self, client):
        _create(client)
        resp = client.get(f"{BASE}/")
        body = resp.json()
        assert body["total"] == 1
        assert len(body["items"]) == 1

    def test_list_pagination_limit(self, client):
        for i in range(5):
            _create(client, {"email": f"user{i}@example.com"})
        resp = client.get(f"{BASE}/?skip=0&limit=2")
        body = resp.json()
        assert body["total"] == 5
        assert len(body["items"]) == 2
        assert body["per_page"] == 2

    def test_list_pagination_skip(self, client):
        for i in range(5):
            _create(client, {"email": f"skip{i}@example.com"})
        resp = client.get(f"{BASE}/?skip=3&limit=10")
        body = resp.json()
        assert len(body["items"]) == 2

    def test_list_filter_by_city(self, client):
        _create(client, {"city": "Boston", "email": "boston@example.com"})
        _create(client, {"city": "Dallas", "email": "dallas@example.com"})
        resp = client.get(f"{BASE}/?city=Boston")
        body = resp.json()
        assert body["total"] == 1
        assert body["items"][0]["city"] == "Boston"

    def test_list_filter_by_state(self, client):
        _create(client, {"state": "NY", "email": "ny@example.com"})
        _create(client, {"state": "CA", "email": "ca@example.com"})
        resp = client.get(f"{BASE}/?state=NY")
        body = resp.json()
        assert body["total"] == 1
        assert body["items"][0]["state"] == "NY"

    def test_list_search_by_name(self, client):
        _create(client, {"first_name": "Unique", "email": "unique@example.com"})
        _create(client, {"first_name": "Other", "email": "other@example.com"})
        resp = client.get(f"{BASE}/?search=Unique")
        body = resp.json()
        assert body["total"] == 1

    def test_list_search_case_insensitive(self, client):
        _create(client)
        resp = client.get(f"{BASE}/?search=DIANA")
        assert resp.json()["total"] == 1

    def test_list_page_number_in_response(self, client):
        resp = client.get(f"{BASE}/?skip=0&limit=10")
        assert resp.json()["page"] == 1

    def test_list_invalid_limit_returns_422(self, client):
        resp = client.get(f"{BASE}/?limit=0")
        assert resp.status_code == 422

    def test_list_limit_exceeds_max_returns_422(self, client):
        resp = client.get(f"{BASE}/?limit=101")
        assert resp.status_code == 422


# ===========================================================================
# GET /customers/{id}
# ===========================================================================
class TestGetCustomer:
    def test_get_existing_customer(self, client):
        created = _create(client)
        resp = client.get(f"{BASE}/{created['customer_id']}")
        assert resp.status_code == 200
        assert resp.json()["customer_id"] == created["customer_id"]

    def test_get_nonexistent_returns_404(self, client):
        resp = client.get(f"{BASE}/9999")
        assert resp.status_code == 404

    def test_get_response_contains_all_fields(self, client):
        created = _create(client)
        body = client.get(f"{BASE}/{created['customer_id']}").json()
        for field in ("customer_id", "first_name", "last_name", "email",
                      "phone", "address", "city", "state", "zip_code",
                      "country", "created_at", "updated_at"):
            assert field in body, f"Missing field: {field}"


# ===========================================================================
# PUT /customers/{id}
# ===========================================================================
class TestUpdateCustomer:
    def test_update_single_field(self, client):
        created = _create(client)
        resp = client.put(f"{BASE}/{created['customer_id']}", json={"city": "Seattle"})
        assert resp.status_code == 200
        assert resp.json()["city"] == "Seattle"

    def test_update_preserves_other_fields(self, client):
        created = _create(client)
        client.put(f"{BASE}/{created['customer_id']}", json={"city": "Miami"})
        body = client.get(f"{BASE}/{created['customer_id']}").json()
        assert body["email"] == VALID_PAYLOAD["email"]
        assert body["first_name"] == VALID_PAYLOAD["first_name"]

    def test_update_nonexistent_returns_404(self, client):
        resp = client.put(f"{BASE}/9999", json={"city": "Nowhere"})
        assert resp.status_code == 404

    def test_update_invalid_email_returns_422(self, client):
        created = _create(client)
        resp = client.put(f"{BASE}/{created['customer_id']}", json={"email": "bad-email"})
        assert resp.status_code == 422

    def test_update_email_conflict_returns_409(self, client):
        c1 = _create(client, {"email": "c1@example.com"})
        _create(client, {"email": "c2@example.com"})
        resp = client.put(f"{BASE}/{c1['customer_id']}", json={"email": "c2@example.com"})
        assert resp.status_code == 409

    def test_full_update(self, client):
        created = _create(client)
        new_data = {
            "first_name": "Clark",
            "last_name": "Kent",
            "email": "clark.kent@dailyplanet.com",
            "phone": "+1-555-9999",
            "address": "344 Clinton St",
            "city": "Metropolis",
            "state": "NY",
            "zip_code": "10001",
            "country": "USA",
        }
        resp = client.put(f"{BASE}/{created['customer_id']}", json=new_data)
        assert resp.status_code == 200
        body = resp.json()
        assert body["first_name"] == "Clark"
        assert body["city"] == "Metropolis"


# ===========================================================================
# DELETE /customers/{id}
# ===========================================================================
class TestDeleteCustomer:
    def test_delete_existing_returns_204(self, client):
        created = _create(client)
        resp = client.delete(f"{BASE}/{created['customer_id']}")
        assert resp.status_code == 204

    def test_delete_removes_customer(self, client):
        created = _create(client)
        client.delete(f"{BASE}/{created['customer_id']}")
        resp = client.get(f"{BASE}/{created['customer_id']}")
        assert resp.status_code == 404

    def test_delete_nonexistent_returns_404(self, client):
        resp = client.delete(f"{BASE}/9999")
        assert resp.status_code == 404

    def test_delete_reduces_list_total(self, client):
        c1 = _create(client, {"email": "del1@example.com"})
        _create(client, {"email": "del2@example.com"})
        client.delete(f"{BASE}/{c1['customer_id']}")
        body = client.get(f"{BASE}/").json()
        assert body["total"] == 1


# ===========================================================================
# GET /customers/stats/count
# ===========================================================================
class TestCustomerCount:
    def test_count_empty_db(self, client):
        resp = client.get(f"{BASE}/stats/count")
        assert resp.status_code == 200
        assert resp.json()["count"] == 0

    def test_count_after_create(self, client):
        _create(client)
        resp = client.get(f"{BASE}/stats/count")
        assert resp.json()["count"] == 1

    def test_count_after_delete(self, client):
        created = _create(client)
        client.delete(f"{BASE}/{created['customer_id']}")
        resp = client.get(f"{BASE}/stats/count")
        assert resp.json()["count"] == 0


# ===========================================================================
# End-to-end workflow
# ===========================================================================
class TestFullCRUDWorkflow:
    def test_create_read_update_delete(self, client):
        # Create
        created = _create(client)
        cid = created["customer_id"]

        # Read
        assert client.get(f"{BASE}/{cid}").status_code == 200

        # Update
        resp = client.put(f"{BASE}/{cid}", json={"city": "Portland"})
        assert resp.status_code == 200
        assert resp.json()["city"] == "Portland"

        # Verify update persisted
        assert client.get(f"{BASE}/{cid}").json()["city"] == "Portland"

        # Delete
        assert client.delete(f"{BASE}/{cid}").status_code == 204

        # Confirm gone
        assert client.get(f"{BASE}/{cid}").status_code == 404
