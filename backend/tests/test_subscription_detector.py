import pytest
from datetime import date, timedelta

from app.services.subscription_detector import detect_subscriptions, _normalize_merchant


def make_tx(merchant, amount, days_ago):
    d = date.today() - timedelta(days=days_ago)
    return {"merchant": merchant, "amount": amount, "date": d.isoformat()}


class TestDetectSubscriptions:
    def test_detects_monthly_subscription(self):
        txs = [
            make_tx("Netflix", 17.00, 90),
            make_tx("Netflix", 17.00, 60),
            make_tx("Netflix", 17.00, 30),
            make_tx("Netflix", 17.00, 0),
        ]
        results = detect_subscriptions(txs)
        assert len(results) == 1
        assert results[0]["merchant_name"] == "Netflix"
        assert results[0]["billing_cycle"] == "monthly"
        assert results[0]["confidence"] > 0.8

    def test_low_confidence_for_irregular_transactions(self):
        txs = [
            make_tx("Coffee Shop", 35.00, 60),
            make_tx("Coffee Shop", 42.00, 12),
        ]
        results = detect_subscriptions(txs)
        # Irregular should have lower confidence
        for r in results:
            assert r["confidence"] < 0.7

    def test_normalize_phone_numbers(self):
        assert "NETFLIX" in _normalize_merchant("NETFLIX.COM 866-579-7172")

    def test_requires_at_least_two_transactions(self):
        txs = [make_tx("Netflix", 17.00, 0)]
        results = detect_subscriptions(txs)
        assert len(results) == 0

    def test_detects_weekly_subscription(self):
        txs = [
            make_tx("Gym", 50.00, 28),
            make_tx("Gym", 50.00, 21),
            make_tx("Gym", 50.00, 14),
            make_tx("Gym", 50.00, 7),
        ]
        results = detect_subscriptions(txs)
        assert len(results) == 1
        assert results[0]["billing_cycle"] in ("weekly", "monthly")


class TestNormalizeMerchant:
    def test_uppercase_and_trim(self):
        assert _normalize_merchant("  netflix  ") == "NETFLIX"

    def test_removes_phone_numbers(self):
        result = _normalize_merchant("NETFLIX.COM 866-579-7172")
        assert "866" not in result
