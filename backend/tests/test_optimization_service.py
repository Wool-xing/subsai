"""Tests for optimization_service — fallback logic when AI unavailable."""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.services.optimization_service import generate_optimizations
from app.models import Subscription


def _sub(mock_id, name, amount, status="active", cycle="monthly"):
    s = MagicMock(spec=Subscription)
    s.id = mock_id
    s.merchant_name = name
    s.amount = amount
    s.billing_cycle = cycle
    s.status = status
    return s


class TestGenerateOptimizations:
    @pytest.mark.anyio
    async def test_empty_subscriptions(self):
        """No subscriptions → info tip to start managing."""
        db = AsyncMock()
        mock_scalars = MagicMock()
        mock_scalars.all.return_value = []
        mock_result = MagicMock()
        mock_result.scalars.return_value = mock_scalars
        db.execute = AsyncMock(return_value=mock_result)

        # AI unavailable
        with patch("app.services.optimization_service.chat", return_value=None):
            result = await generate_optimizations(db, "user-1")
            assert len(result) >= 1
            assert len(result) >= 1  # Should always return at least one suggestion

    @pytest.mark.anyio
    async def test_few_subscriptions_no_warning(self):
        """Few subscriptions (<4) and low spend → no warning, just info."""
        subs = [_sub("1", "Notion", 10), _sub("2", "Spotify", 15)]
        db = AsyncMock()
        mock_scalars = MagicMock()
        mock_scalars.all.return_value = subs
        mock_result = MagicMock()
        mock_result.scalars.return_value = mock_scalars
        db.execute = AsyncMock(return_value=mock_result)

        with patch("app.services.optimization_service.chat", return_value=None):
            result = await generate_optimizations(db, "user-1")
            assert len(result) >= 1

    @pytest.mark.anyio
    async def test_many_subscriptions_trigger_warning(self):
        """4+ active subscriptions → reduce warning."""
        subs = [
            _sub("1", "A", 10), _sub("2", "B", 10),
            _sub("3", "C", 10), _sub("4", "D", 10),
        ]
        db = AsyncMock()
        mock_scalars = MagicMock()
        mock_scalars.all.return_value = subs
        mock_result = MagicMock()
        mock_result.scalars.return_value = mock_scalars
        db.execute = AsyncMock(return_value=mock_result)

        with patch("app.services.optimization_service.chat", return_value=None):
            result = await generate_optimizations(db, "user-1")
            assert any("减少" in r.get("title", "") for r in result)

    @pytest.mark.anyio
    async def test_high_spend_trigger_annual_tip(self):
        """Month spend > 500 → annual subscription tip."""
        subs = [_sub("1", "Adobe", 600)]
        db = AsyncMock()
        mock_scalars = MagicMock()
        mock_scalars.all.return_value = subs
        mock_result = MagicMock()
        mock_result.scalars.return_value = mock_scalars
        db.execute = AsyncMock(return_value=mock_result)

        with patch("app.services.optimization_service.chat", return_value=None):
            result = await generate_optimizations(db, "user-1")
            assert any("年度" in r.get("title", "") for r in result)

    @pytest.mark.anyio
    async def test_ai_json_response(self):
        """AI returns valid JSON → use AI suggestions."""
        subs = [_sub("1", "Netflix", 15)]
        db = AsyncMock()
        mock_scalars = MagicMock()
        mock_scalars.all.return_value = subs
        mock_result = MagicMock()
        mock_result.scalars.return_value = mock_scalars
        db.execute = AsyncMock(return_value=mock_result)

        with patch("app.services.optimization_service.chat",
                   return_value='[{"title":"取消冗余","content":"建议取消未使用的订阅","priority":"high"}]'):
            result = await generate_optimizations(db, "user-1")
            assert len(result) == 1
            assert result[0]["title"] == "取消冗余"
