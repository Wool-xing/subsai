"""Smoke tests — critical path e2e verification.

Covers: auth (register + login), subscriptions, bills, alerts, income, tax, insurance, push.
Uses TestClient with SQLite in-memory backend.
"""


class TestAuth:
    """Register → Login → Token validation."""

    def test_register_and_login(self, client):
        # Register
        resp = client.post("/auth/register", json={"phone": "13900000001", "password": "test12345678"})
        assert resp.status_code == 200, resp.text
        data = resp.json()
        assert "access_token" in data
        token = data["access_token"]

        # Login with same credentials
        resp2 = client.post("/auth/login", json={"phone": "13900000001", "password": "test12345678"})
        assert resp2.status_code == 200
        assert "access_token" in resp2.json()

    def test_login_invalid_password(self, client):
        client.post("/auth/register", json={"phone": "13900000002", "password": "test12345678"})
        resp = client.post("/auth/login", json={"phone": "13900000002", "password": "wrongpass"})
        assert resp.status_code == 401

    def test_protected_route_without_token(self, client):
        resp = client.get("/subscriptions/")
        assert resp.status_code == 401 or resp.status_code == 422


class TestSubscriptions:
    """CRUD — the core subscription management flow."""

    def test_create_and_list(self, client):
        token = _register_and_login(client, "13900000010")
        headers = {"Authorization": f"Bearer {token}"}

        # Create
        resp = client.post("/subscriptions/", json={
            "merchant_name": "Notion",
            "amount": 10.0,
            "billing_cycle": "monthly",
            "payment_method": "alipay",
        }, headers=headers)
        assert resp.status_code == 200, resp.text
        sub = resp.json()
        assert sub["merchant_name"] == "Notion"

        # List
        resp2 = client.get("/subscriptions/", headers=headers)
        assert resp2.status_code == 200
        items = resp2.json().get("items", [])
        assert len(items) >= 1

    def test_cancel_subscription(self, client):
        token = _register_and_login(client, "13900000011")
        headers = {"Authorization": f"Bearer {token}"}

        resp = client.post("/subscriptions/", json={
            "merchant_name": "ChatGPT",
            "amount": 20.0,
            "billing_cycle": "monthly",
        }, headers=headers)
        sub_id = resp.json()["id"]

        resp2 = client.delete(f"/subscriptions/{sub_id}", headers=headers)
        assert resp2.status_code == 200


class TestBills:
    """Bill dashboard and import."""

    def test_dashboard_empty(self, client):
        token = _register_and_login(client, "13900000020")
        headers = {"Authorization": f"Bearer {token}"}
        resp = client.get("/bills/dashboard", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "monthly_spend" in data


class TestAlerts:
    """Alert generation — trial ending, price change, unused detection."""

    def test_alerts_no_crash_without_data(self, client):
        token = _register_and_login(client, "13900000030")
        headers = {"Authorization": f"Bearer {token}"}
        resp = client.get("/alerts/", headers=headers)
        assert resp.status_code == 200
        assert "items" in resp.json()


class TestIncome:
    """Income sync and dashboard (merged from virtue)."""

    def test_sync_and_dashboard(self, client):
        token = _register_and_login(client, "13900000040")
        headers = {"Authorization": f"Bearer {token}"}

        # Sync income
        resp = client.post("/income/sync", json={
            "platform": "wechat",
            "transactions": [
                {"amount": 5000, "currency": "CNY", "amount_cny": 5000,
                 "category": "project", "date": "2026-06-01T10:00:00", "description": "UI设计"},
                {"amount": 3000, "currency": "CNY", "amount_cny": 3000,
                 "category": "project", "date": "2026-06-15T10:00:00", "description": "前端开发"},
            ],
        }, headers=headers)
        assert resp.status_code == 200

        # Dashboard
        resp2 = client.get("/income/dashboard", headers=headers)
        assert resp2.status_code == 200
        data = resp2.json()
        assert data["monthly_total"] >= 8000

    def test_connections(self, client):
        token = _register_and_login(client, "13900000041")
        headers = {"Authorization": f"Bearer {token}"}
        # No connections yet
        resp = client.get("/income/connections", headers=headers)
        assert resp.status_code == 200


class TestTax:
    """Tax estimation (merged from virtue)."""

    def test_tax_summary_empty(self, client):
        token = _register_and_login(client, "13900000050")
        headers = {"Authorization": f"Bearer {token}"}
        resp = client.get("/tax/summary", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "estimated_tax" in data


class TestInsurance:
    """Insurance status and gap diagnosis (merged from virtue)."""

    def test_insurance_status(self, client):
        token = _register_and_login(client, "13900000060")
        headers = {"Authorization": f"Bearer {token}"}
        resp = client.get("/insurance/status", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "health_score" in data

    def test_diagnose_gaps(self, client):
        token = _register_and_login(client, "13900000061")
        headers = {"Authorization": f"Bearer {token}"}
        resp = client.post("/insurance/diagnose", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "gaps" in data
        assert data["total_gaps"] >= 1


class TestPush:
    """Push token registration."""

    def test_register_push_token(self, client):
        token = _register_and_login(client, "13900000070")
        headers = {"Authorization": f"Bearer {token}"}
        resp = client.post("/push/register", json={
            "token": "ExponentPushToken[test123]",
            "platform": "expo",
        }, headers=headers)
        assert resp.status_code == 200

    def test_token_hijack_rejected(self, client):
        """Security: registering another user's token must return 409."""
        token_a = _register_and_login(client, "13900000071")
        token_b = _register_and_login(client, "13900000072")

        # User A registers token
        client.post("/push/register", json={
            "token": "ExponentPushToken[hijack_test]",
        }, headers={"Authorization": f"Bearer {token_a}"})

        # User B tries to hijack
        resp = client.post("/push/register", json={
            "token": "ExponentPushToken[hijack_test]",
        }, headers={"Authorization": f"Bearer {token_b}"})
        assert resp.status_code == 409

    def test_unregister(self, client):
        token = _register_and_login(client, "13900000073")
        headers = {"Authorization": f"Bearer {token}"}
        client.post("/push/register", json={"token": "ExponentPushToken[unreg]"}, headers=headers)
        resp = client.post("/push/unregister", json={"token": "ExponentPushToken[unreg]"}, headers=headers)
        assert resp.status_code == 200


class TestHealth:
    """Health endpoint — must always return 200."""

    def test_health(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"


# ── Helpers ──

def _register_and_login(client, phone: str) -> str:
    """Register then login. Returns access_token."""
    # Register first
    r = client.post("/auth/register", json={"phone": phone, "password": "test12345678"})
    # Login — always works if registered (or already exists)
    resp = client.post("/auth/login", json={"phone": phone, "password": "test12345678"})
    assert resp.status_code == 200, f"Login failed for {phone}: {resp.status_code} {resp.text}"
    return resp.json()["access_token"]
