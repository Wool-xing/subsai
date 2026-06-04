"""Unit tests for income_classifier — pure logic, no external dependencies."""
import pytest
from app.services.income_classifier import classify_income, analyze_income_patterns, forecast_income


class TestClassifyIncome:
    def test_classify_project_keyword(self):
        result = classify_income("UI设计项目", 5000, "wechat")
        assert result["category"] == "project"
        assert result["confidence"] == 0.8

    def test_classify_ad_keyword(self):
        result = classify_income("广告推广收入", 200, "alipay")
        assert result["category"] == "ad"

    def test_classify_sponsor(self):
        result = classify_income("赞助支持", 1000, "paypal")
        assert result["category"] == "sponsor"

    def test_classify_course_sale(self):
        result = classify_income("课程销售收入", 299, "wechat")
        assert result["category"] == "course_sale"

    def test_classify_consulting(self):
        result = classify_income("咨询费", 3000, "bank")
        assert result["category"] == "consulting"

    def test_classify_refund(self):
        result = classify_income("退款返还", -500, "alipay")
        assert result["category"] == "refund"

    def test_classify_royalty(self):
        result = classify_income("版税分成", 20000, "wechat")
        assert result["category"] == "royalty"

    def test_classify_unknown_large_amount_as_project(self):
        result = classify_income("其他收入", 15000, "bank")
        assert result["category"] == "project"

    def test_classify_unknown_small_as_other(self):
        result = classify_income("杂项", 50, "wechat")
        assert result["category"] == "other"

    def test_confidence_high_for_matched(self):
        result = classify_income("项目开发", 5000, "wechat")
        assert result["confidence"] == 0.8

    def test_confidence_low_for_unknown(self):
        result = classify_income("xyz", 50, "bank")
        assert result["confidence"] == 0.3

    def test_returns_tax_category(self):
        result = classify_income("项目外包", 5000, "wechat")
        assert result["tax_category"] == "劳务报酬"

    def test_returns_recurring_flag(self):
        result = classify_income("订阅会员费", 30, "alipay")
        assert result["is_recurring"] is True

    def test_returns_non_recurring(self):
        result = classify_income("一次性项目", 5000, "wechat")
        assert result["is_recurring"] is False

    def test_english_keywords_work(self):
        result = classify_income("freelance project", 3000, "paypal")
        assert result["category"] == "project"


class TestAnalyzeIncomePatterns:
    def test_empty_records(self):
        result = analyze_income_patterns([])
        assert result["total_income"] == 0
        assert result["trend"] == "stable"

    def test_single_record(self):
        records = [{"amount": 5000, "source_platform": "wechat", "category": "project", "transaction_at": "2026-06-01"}]
        result = analyze_income_patterns(records)
        assert result["total_income"] == 5000
        assert result["month_count"] == 1

    def test_trend_rising(self):
        records = [
            {"amount": 1000, "transaction_at": "2026-01-01", "source_platform": "w", "category": "p"},
            {"amount": 1000, "transaction_at": "2026-02-01", "source_platform": "w", "category": "p"},
            {"amount": 1000, "transaction_at": "2026-03-01", "source_platform": "w", "category": "p"},
            {"amount": 2000, "transaction_at": "2026-04-01", "source_platform": "w", "category": "p"},
            {"amount": 2000, "transaction_at": "2026-05-01", "source_platform": "w", "category": "p"},
            {"amount": 2000, "transaction_at": "2026-06-01", "source_platform": "w", "category": "p"},
        ]
        result = analyze_income_patterns(records)
        assert result["trend"] == "rising"

    def test_top_sources(self):
        records = [
            {"amount": 5000, "source_platform": "wechat", "category": "p", "transaction_at": "2026-06-01"},
            {"amount": 3000, "source_platform": "alipay", "category": "p", "transaction_at": "2026-05-01"},
        ]
        result = analyze_income_patterns(records)
        assert result["top_sources"][0]["name"] == "wechat"

    def test_high_concentration_insight(self):
        records = [
            {"amount": 9000, "source_platform": "w", "category": "project", "transaction_at": "2026-06-01"},
            {"amount": 1000, "source_platform": "w", "category": "ad", "transaction_at": "2026-05-01"},
        ]
        result = analyze_income_patterns(records)
        # >60% from one category should trigger insight
        assert any("集中" in i for i in result["insights"])

    def test_volatility_insight(self):
        records = [
            {"amount": 10000, "transaction_at": "2026-01-01", "source_platform": "w", "category": "p"},
            {"amount": 1000, "transaction_at": "2026-02-01", "source_platform": "w", "category": "p"},
            {"amount": 9000, "transaction_at": "2026-03-01", "source_platform": "w", "category": "p"},
        ]
        result = analyze_income_patterns(records)
        assert any("波动" in i for i in result["insights"])


class TestForecastIncome:
    def test_empty_records(self):
        result = forecast_income([])
        assert result["confidence"] == "low"
        assert result["forecast"] == []

    def test_single_record_forecast(self):
        records = [{"amount": 5000, "transaction_at": "2026-06-01"}]
        result = forecast_income(records)
        assert len(result["forecast"]) == 3
        assert result["forecast"][0]["amount"] == 5000

    def test_confidence_high_with_stable_income(self):
        records = [
            {"amount": 5000, "transaction_at": f"2026-{i:02d}-01"} for i in range(1, 7)
        ]
        result = forecast_income(records)
        assert result["confidence"] == "high"

    def test_confidence_low_with_few_records(self):
        records = [{"amount": 5000, "transaction_at": "2026-06-01"}]
        result = forecast_income(records)
        assert result["confidence"] == "low"

    def test_custom_months_ahead(self):
        records = [{"amount": 5000, "transaction_at": "2026-06-01"}]
        result = forecast_income(records, months_ahead=6)
        assert len(result["forecast"]) == 6
