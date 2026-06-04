"""Pydantic schema validation tests."""
import pytest
from pydantic import ValidationError


class TestSchemas:
    def test_health_response(self):
        from app.schemas import HealthResponse
        h = HealthResponse(status="ok", database="ok", version="1.0")
        assert h.status == "ok"

    def test_token_response(self):
        from app.schemas import TokenResponse
        t = TokenResponse(access_token="tok123")
        assert t.access_token == "tok123"
        assert t.token_type == "bearer"

    def test_user_response(self):
        from app.schemas import UserResponse
        u = UserResponse(id="id1", phone="13800000001")
        assert u.id == "id1"

    def test_subscription_out(self):
        from app.schemas import SubscriptionOut
        s = SubscriptionOut(id="s1", merchant_name="Netflix", amount=15.0,
                            currency="CNY", billing_cycle="monthly",
                            confidence=0.9, status="active")
        assert s.merchant_name == "Netflix"

    def test_subscription_out_missing_required(self):
        from app.schemas import SubscriptionOut
        with pytest.raises(ValidationError):
            SubscriptionOut(id="s1")

    def test_health_ai_response(self):
        from app.schemas import AIHealthResponse
        r = AIHealthResponse(ai_available=True)
        assert r.ai_available is True
