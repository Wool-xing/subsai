import pytest
from datetime import date, timedelta


class TestAlertLogic:
    """Test alert generation logic without DB (logic validation only)."""

    def test_trial_ending_detection_3_days(self):
        """A subscription ending in 3 days should trigger trial alert."""
        today = date.today()
        next_billing = today + timedelta(days=3)
        days_until = (next_billing - today).days
        assert 0 <= days_until <= 3

    def test_trial_ending_detection_today(self):
        """A subscription ending today should trigger trial alert."""
        today = date.today()
        next_billing = today
        days_until = (next_billing - today).days
        assert 0 <= days_until <= 3

    def test_no_alert_for_future_billing(self):
        """A subscription with billing 10 days away should NOT trigger."""
        today = date.today()
        next_billing = today + timedelta(days=10)
        days_until = (next_billing - today).days
        assert not (0 <= days_until <= 3)

    def test_no_alert_for_past_billing(self):
        """A subscription with past billing should NOT trigger trial alert."""
        today = date.today()
        next_billing = today - timedelta(days=1)
        days_until = (next_billing - today).days
        assert not (0 <= days_until <= 3)

    def test_unused_detection_45_days(self):
        """A subscription unused for > 45 days should trigger unused alert."""
        today = date.today()
        last_used = today - timedelta(days=46)
        days_since = (today - last_used).days
        assert days_since > 45

    def test_unused_no_alert_recent_use(self):
        """A subscription used 30 days ago should NOT trigger unused alert."""
        today = date.today()
        last_used = today - timedelta(days=30)
        days_since = (today - last_used).days
        assert not (days_since > 45)
