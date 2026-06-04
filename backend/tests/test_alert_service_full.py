"""Full alert service tests with mocked DB — covers generate_alerts flow."""
import pytest
from datetime import date, timedelta
from unittest.mock import AsyncMock, MagicMock, patch
from app.services.alert_service import generate_alerts
from app.models import Subscription, Alert, BillingHistory


def _mock_db(subscriptions=None, billing_history=None):
    """Build a mocked AsyncSession that returns given subscriptions and billing records."""
    db = AsyncMock()
    sub_rows = subscriptions or []
    bill_rows = billing_history or []

    async def mock_execute(stmt):
        result = MagicMock()
        if hasattr(stmt, 'whereclause'):
            # It's a select — return relevant data
            result.scalars.return_value.all.return_value = sub_rows
        else:
            result.scalars.return_value.all.return_value = bill_rows
        return result

    db.execute = AsyncMock()
    return db


def _sub(**overrides):
    """Create a mock Subscription."""
    defaults = {
        "id": "sub-1", "user_id": "user-1", "merchant_name": "Test",
        "amount": 10.0, "billing_cycle": "monthly",
        "next_billing_date": date.today() + timedelta(days=3),
        "status": "active", "payment_method": "alipay",
    }
    defaults.update(overrides)
    sub = MagicMock(spec=Subscription)
    for k, v in defaults.items():
        setattr(sub, k, v)
    return sub


class TestGenerateAlerts:
    @pytest.mark.anyio
    async def test_no_subscriptions_returns_empty(self):
        """No active subscriptions → no alerts."""
        db = AsyncMock()
        # Mock execute to return empty subscription list
        mock_scalars = MagicMock()
        mock_scalars.all.return_value = []
        mock_result = MagicMock()
        mock_result.scalars.return_value = mock_scalars
        db.execute = AsyncMock(return_value=mock_result)

        alerts = await generate_alerts(db, "user-1")
        assert alerts == []

    @pytest.mark.anyio
    async def test_trial_ending_alert(self):
        """Subscription ending in 3 days → trial_ending alert."""
        sub = _sub(id="s1", next_billing_date=date.today() + timedelta(days=3),
                    merchant_name="Netflix", amount=15.0)

        # First call: subscriptions list. Second: check for existing alert.
        call_count = [0]

        async def mock_exec(stmt):
            call_count[0] += 1
            result = MagicMock()
            mock_scalars = MagicMock()
            if call_count[0] == 1:
                mock_scalars.all.return_value = [sub]
            else:
                # Alert existence check — return None (no existing alert)
                mock_scalars.first.return_value = None
                mock_scalars.all.return_value = []
            result.scalars.return_value = mock_scalars
            return result

        db = AsyncMock()
        db.execute = mock_exec

        alerts = await generate_alerts(db, "user-1")
        assert len(alerts) >= 1
        trial_alert = [a for a in alerts if a.alert_type == "trial_ending"]
        assert len(trial_alert) == 1
        assert "Netflix" in trial_alert[0].title

    @pytest.mark.anyio
    async def test_far_future_no_trial_alert(self):
        """Subscription ending in 30 days → no trial alert."""
        sub = _sub(id="s2", next_billing_date=date.today() + timedelta(days=30))

        call_count = [0]
        async def mock_exec(stmt):
            call_count[0] += 1
            result = MagicMock()
            mock_scalars = MagicMock()
            if call_count[0] == 1:
                mock_scalars.all.return_value = [sub]
            else:
                mock_scalars.first.return_value = None
                mock_scalars.all.return_value = []
            result.scalars.return_value = mock_scalars
            return result

        db = AsyncMock()
        db.execute = mock_exec

        alerts = await generate_alerts(db, "user-1")
        trial_alerts = [a for a in alerts if a.alert_type == "trial_ending"]
        assert len(trial_alerts) == 0

    @pytest.mark.anyio
    async def test_yearly_renewal_alert(self):
        """Yearly subscription > 100元 ending soon → yearly_renewal alert."""
        sub = _sub(id="s3", billing_cycle="yearly", amount=200.0,
                    next_billing_date=date.today() + timedelta(days=7),
                    merchant_name="Adobe Creative Cloud")

        call_count = [0]
        async def mock_exec(stmt):
            call_count[0] += 1
            result = MagicMock()
            mock_scalars = MagicMock()
            if call_count[0] == 1:
                mock_scalars.all.return_value = [sub]
            else:
                mock_scalars.first.return_value = None
                mock_scalars.all.return_value = []
            result.scalars.return_value = mock_scalars
            return result

        db = AsyncMock()
        db.execute = mock_exec

        alerts = await generate_alerts(db, "user-1")
        yearly = [a for a in alerts if a.alert_type == "yearly_renewal"]
        assert len(yearly) == 1
        assert "年费" in yearly[0].title

    @pytest.mark.anyio
    async def test_duplicate_alert_prevented(self):
        """Existing recent alert → no duplicate generated."""
        sub = _sub(id="s4", next_billing_date=date.today() + timedelta(days=3),
                    merchant_name="Spotify")

        # Track which query we're on to return different results
        stmt_type = [0]  # 0=subs, 1+=check calls

        async def mock_exec(stmt):
            result = MagicMock()
            mock_scalars = MagicMock()
            stmt_str = str(stmt)

            if "subscriptions" in stmt_str and "user_id" in stmt_str:
                # Subscription list query
                mock_scalars.all.return_value = [sub]
            elif "alerts" in stmt_str:
                # Alert existence check → return existing alert
                existing = MagicMock()
                existing.alert_type = "trial_ending"
                existing.subscription_id = "s4"
                mock_scalars.first.return_value = existing
                mock_scalars.all.return_value = []
            elif "billing_history" in stmt_str:
                # Billing history query from _check_unused/_check_price_change
                mock_scalars.all.return_value = []
                mock_scalars.first.return_value = None
            else:
                mock_scalars.all.return_value = []
                mock_scalars.first.return_value = None

            result.scalars.return_value = mock_scalars
            return result

        db = AsyncMock()
        db.execute = mock_exec

        alerts = await generate_alerts(db, "user-1")
        trial = [a for a in alerts if a.alert_type == "trial_ending"]
        assert len(trial) == 0
