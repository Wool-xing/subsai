"""Tests for price_tracker — pure logic comparing user prices to market reference."""
from app.services.price_tracker import find_service, check_price, check_all_subscriptions


class TestFindService:
    def test_exact_match(self):
        result = find_service("Netflix")
        assert result is not None
        assert result["category"] == "视频娱乐"

    def test_fuzzy_match(self):
        result = find_service("netflix standard")
        assert result is not None

    def test_chinese_service(self):
        result = find_service("Bilibili大会员")
        assert result is not None

    def test_no_match(self):
        result = find_service("UnknownService123")
        assert result is None


class TestCheckPrice:
    def test_unknown_service(self):
        result = check_price("UnknownService", 10)
        assert result["found"] is False

    def test_matched_service_no_overpay(self):
        result = check_price("Netflix", 58.0)
        assert result["found"] is True
        assert result["is_overpaying"] is False

    def test_overpay_detected(self):
        result = check_price("Netflix", 200.0)
        assert result["found"] is True
        assert result["is_overpaying"] is True

    def test_yearly_billing(self):
        result = check_price("Microsoft 365", 398.0, "yearly")
        assert result["found"] is True

    def test_spotify_individual(self):
        result = check_price("Spotify", 10.99)
        assert result["found"] is True

    def test_cancel_info_provided(self):
        result = check_price("Netflix", 58.0)
        assert result["cancel_info"]["url"]
        assert len(result["cancel_info"]["steps"]) > 0

    def test_available_plans(self):
        result = check_price("Netflix", 58.0)
        assert len(result["available_plans"]) >= 3

    def test_yearly_saving_potential(self):
        result = check_price("Microsoft 365", 49.0, "monthly")
        assert result["yearly_saving_potential"] is not None
        assert result["yearly_saving_potential"] > 0


class TestCheckAllSubscriptions:
    def test_empty_list(self):
        result = check_all_subscriptions([])
        assert result["checked"] == 0

    def test_multiple_services(self):
        class Sub:
            def __init__(self, name, amount, cycle="monthly"):
                self.merchant_name = name
                self.amount = amount
                self.billing_cycle = cycle
        subs = [
            Sub("Netflix", 58.0),
            Sub("Spotify", 10.99),
            Sub("UnknownX", 99.0),
        ]
        result = check_all_subscriptions(subs)
        assert result["checked"] == 2  # 2 known, 1 unknown
        assert "details" in result
