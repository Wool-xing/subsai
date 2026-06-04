"""Alert service — price change and unused detection with mocked DB."""
import pytest
from datetime import date, timedelta
from unittest.mock import AsyncMock, MagicMock
from app.services.alert_service import generate_alerts
from app.models import Subscription, BillingHistory


def _sub_info(**overrides):
    s = MagicMock(spec=Subscription)
    defaults = {"id": "sub-1", "user_id": "u1", "merchant_name": "A", "amount": 10.0,
                 "billing_cycle": "monthly", "next_billing_date": date.today() + timedelta(days=60),
                 "status": "active", "payment_method": "alipay"}
    defaults.update(overrides)
    for k, v in defaults.items():
        setattr(s, k, v)
    return s


def _mock_exec(sub, bills=None):
    """Build a mock execute function that returns sub list + billing history."""
    bill_list = bills or []
    call_count = [0]

    async def execute(stmt):
        call_count[0] += 1
        result = MagicMock()
        mock_scalars = MagicMock()
        stmt_str = str(stmt)

        if "subscriptions" in stmt_str:
            mock_scalars.all.return_value = [sub]
        elif "billing_history" in stmt_str:
            if "limit" in stmt_str or "order_by" in stmt_str:
                mock_scalars.all.return_value = bill_list
            else:
                mock_scalars.all.return_value = bill_list
            mock_scalars.first.return_value = bill_list[0] if bill_list else None
        else:
            # Alert existence check — maybe triggered per sub
            mock_scalars.first.return_value = None
            mock_scalars.all.return_value = []
        result.scalars.return_value = mock_scalars
        return result

    return execute


class TestUnused:
    @pytest.mark.anyio
    async def test_unused_detection(self):
        """Last billing 60 days ago → unused alert."""
        sub = _sub_info(id="s2", merchant_name="Zoom", amount=15.0,
                         next_billing_date=date.today() + timedelta(days=60))

        last_bill = MagicMock(spec=BillingHistory)
        last_bill.billed_at = MagicMock()
        last_bill.billed_at.date.return_value = date.today() - timedelta(days=60)

        call_count = [0]
        async def mock_exec(stmt):
            call_count[0] += 1
            result = MagicMock()
            mock_scalars = MagicMock()
            stmt_str = str(stmt)

            if "subscriptions" in stmt_str:
                mock_scalars.all.return_value = [sub]
            elif "billing_history" in stmt_str:
                # BillingHistory query for price_change (first) and unused (later)
                mock_scalars.all.return_value = [last_bill]
                mock_scalars.first.return_value = last_bill
            else:
                mock_scalars.first.return_value = None
                mock_scalars.all.return_value = []
            result.scalars.return_value = mock_scalars
            return result

        db = AsyncMock()
        db.execute = mock_exec

        alerts = await generate_alerts(db, "u1")
        unused_alerts = [a for a in alerts if a.alert_type == "unused"]
        assert len(unused_alerts) == 1
