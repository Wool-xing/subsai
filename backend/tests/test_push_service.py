"""Tests for push_service — Expo push notification with mocked httpx."""
import pytest
from unittest.mock import AsyncMock, MagicMock
from sqlalchemy.ext.asyncio import AsyncSession


class TestSendPush:
    @pytest.mark.anyio
    async def test_no_tokens_returns_zero(self):
        """No active push tokens for user — should return 0."""
        db = AsyncMock(spec=AsyncSession)
        mock_scalars = MagicMock()
        mock_scalars.all.return_value = []
        mock_result = MagicMock()
        mock_result.scalars.return_value = mock_scalars
        db.execute = AsyncMock(return_value=mock_result)

        from app.services.push_service import send_push

        result = await send_push(db, "user123", "Title", "Body")
        assert result == 0
