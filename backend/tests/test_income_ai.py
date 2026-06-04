"""Tests for income_ai — fallback logic when AI unavailable."""
from unittest.mock import patch
from app.services.income_ai import analyze_income_trend, tax_saving_tips


class TestAnalyzeIncomeTrend:
    def test_fallback_when_ai_unavailable(self):
        """When AI returns None, should return default fallback text."""
        with patch("app.services.income_ai.chat", return_value=None):
            result = analyze_income_trend([
                {"month": "2026-01", "total": 5000, "platform": "wechat"},
            ])
            assert "收入趋势稳定" in result

    def test_ai_result_stripped(self):
        """AI result with whitespace should be stripped."""
        with patch("app.services.income_ai.chat", return_value=" 建议多元化收入来源  "):
            result = analyze_income_trend([])
            assert result == "建议多元化收入来源"


class TestTaxSavingTips:
    def test_fallback_without_insurance_low_income(self):
        """Without AI and insurance, income < 60k, should return basic tips."""
        with patch("app.services.income_ai.chat", return_value=None):
            tips = tax_saving_tips(annual_income=30000, has_insurance=False)
            assert len(tips) >= 1
            assert any("票据" in t for t in tips)

    def test_fallback_with_insurance_high_income(self):
        """With insurance, high income triggers deduction tips."""
        with patch("app.services.income_ai.chat", return_value=None):
            tips = tax_saving_tips(annual_income=120000, has_insurance=True)
            assert any("专项附加扣除" in t for t in tips)

    def test_fallback_without_insurance(self):
        """Without insurance, should suggest social insurance."""
        with patch("app.services.income_ai.chat", return_value=None):
            tips = tax_saving_tips(annual_income=80000, has_insurance=False)
            assert any("社保" in t for t in tips)

    def test_ai_json_array_response(self):
        """AI returns valid JSON array."""
        with patch("app.services.income_ai.chat", return_value='["建议1", "建议2"]'):
            tips = tax_saving_tips(annual_income=50000)
            assert isinstance(tips, list)
            assert len(tips) == 2

    def test_ai_non_json_response(self):
        """AI returns plain text, not JSON."""
        with patch("app.services.income_ai.chat", return_value="这是一条纯文本建议"):
            tips = tax_saving_tips(annual_income=50000)
            assert isinstance(tips, list)
            assert len(tips) >= 1
