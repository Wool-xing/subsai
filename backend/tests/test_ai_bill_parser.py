"""Tests for ai_bill_parser — pure logic + mocked AI calls."""
import json
import pytest
from unittest.mock import patch, AsyncMock
from app.services import ai_bill_parser


class TestAnalyzeBillPatterns:
    """Pure logic — no external dependencies."""
    @pytest.mark.anyio
    async def test_empty_transactions(self):
        result = await ai_bill_parser.analyze_bill_patterns([])
        assert result["total_spent"] == 0
        assert result.get("transaction_count", 0) == 0

    @pytest.mark.anyio
    async def test_single_transaction(self):
        txs = [{"merchant": "星巴克", "amount": 35, "is_subscription": False}]
        result = await ai_bill_parser.analyze_bill_patterns(txs)
        assert result["total_spent"] == 35
        assert result["subscription_estimate"] == 0

    @pytest.mark.anyio
    async def test_subscription_detection(self):
        txs = [
            {"merchant": "Notion", "amount": 10, "is_subscription": True},
            {"merchant": "ChatGPT", "amount": 20, "is_subscription": True},
            {"merchant": "午餐", "amount": 35, "is_subscription": False},
        ]
        result = await ai_bill_parser.analyze_bill_patterns(txs)
        assert result["total_spent"] == 65
        assert result["subscription_estimate"] == 30
        assert len(result["insights"]) >= 1

    @pytest.mark.anyio
    async def test_top_merchants_sorted(self):
        txs = [
            {"merchant": "A", "amount": 100, "is_subscription": False},
            {"merchant": "B", "amount": 50, "is_subscription": False},
        ]
        result = await ai_bill_parser.analyze_bill_patterns(txs)
        assert result["top_merchants"][0]["name"] == "A"
        assert result["top_merchants"][0]["amount"] == 100

    @pytest.mark.anyio
    async def test_missing_merchant_default(self):
        txs = [{"amount": 50, "is_subscription": False}]
        result = await ai_bill_parser.analyze_bill_patterns(txs)
        assert result["top_merchants"][0]["name"] == "未知"


class TestParseBillWithAI:
    """AI parsing — mock the AI call."""

    @pytest.mark.anyio
    async def test_empty_text(self):
        result = await ai_bill_parser.parse_bill_with_ai("")
        assert result == []

    @pytest.mark.anyio
    async def test_parse_with_ai(self):
        with patch("app.services.ai_bill_parser.ask_ai", new_callable=AsyncMock) as mock_ai:
            mock_ai.return_value = json.dumps([
                {"merchant": "Netflix", "amount": 15, "date": "2026-06-01",
                 "category": "subscription", "is_subscription": True,
                 "billing_cycle": "monthly", "notes": ""}
            ])
            result = await ai_bill_parser.parse_bill_with_ai("Netflix 15元")
            assert len(result) == 1
            assert result[0]["merchant"] == "Netflix"
            assert result[0]["parsed_by"] == "ai"

    @pytest.mark.anyio
    async def test_parse_with_markdown_wrapped_json(self):
        with patch("app.services.ai_bill_parser.ask_ai", new_callable=AsyncMock) as mock_ai:
            mock_ai.return_value = '```json\n[{"merchant": "Spotify", "amount": 9.99, "date": "2026-06-01", "category": "subscription", "is_subscription": true, "billing_cycle": "monthly", "notes": ""}]\n```'
            result = await ai_bill_parser.parse_bill_with_ai("Spotify 9.99")
            assert len(result) == 1
            assert result[0]["merchant"] == "Spotify"

    @pytest.mark.anyio
    async def test_ai_failure_returns_empty(self):
        with patch("app.services.ai_bill_parser.ask_ai", new_callable=AsyncMock) as mock_ai:
            mock_ai.return_value = "not valid json!!"
            result = await ai_bill_parser.parse_bill_with_ai("some text")
            # Falls back, should not crash
            assert isinstance(result, list)


class TestClassifyMerchant:
    @pytest.mark.anyio
    async def test_classify_merchant(self):
        with patch("app.services.ai_bill_parser.ask_ai", new_callable=AsyncMock) as mock_ai:
            mock_ai.return_value = json.dumps({
                "category": "视频娱乐", "subcategory": "流媒体",
                "is_subscription": True, "typical_billing": "monthly",
                "description": "视频流媒体服务"
            })
            result = await ai_bill_parser.classify_merchant("Netflix")
            assert result["category"] == "视频娱乐"
            assert result["is_subscription"] is True

    @pytest.mark.anyio
    async def test_classify_ai_failure_fallback(self):
        with patch("app.services.ai_bill_parser.ask_ai", new_callable=AsyncMock) as mock_ai:
            mock_ai.side_effect = Exception("API error")
            result = await ai_bill_parser.classify_merchant("Something")
            assert result["category"] == "其他"
            assert result["is_subscription"] is False


