"""AI subscription detection engine per PRD §7.3 algorithm."""
import re
from collections import defaultdict
from datetime import datetime, timedelta
from statistics import stdev


def _normalize_merchant(name: str) -> str:
    name = name.upper().strip()
    name = re.sub(r"\s+", " ", name)
    name = re.sub(r"\d{3}[-.]?\d{3}[-.]?\d{4}", "", name)  # strip phone numbers
    name = re.sub(r"\s{2,}", " ", name).strip()
    return name


def detect_subscriptions(transactions: list[dict]) -> list[dict]:
    """Run 4-step subscription detection on raw transactions.

    Each transaction: {merchant, amount, date, ...}
    Returns list of detected subscriptions with confidence scores.
    """
    # Group by normalized merchant
    by_merchant = defaultdict(list)
    for tx in transactions:
        key = _normalize_merchant(tx.get("merchant", ""))
        by_merchant[key].append(tx)

    results = []
    for merchant_name, txs in by_merchant.items():
        if len(txs) < 2:
            continue

        txs_sorted = sorted(txs, key=lambda x: x.get("date", ""))
        amounts = [float(tx["amount"]) for tx in txs_sorted]

        # Amount consistency (step 2)
        amount_score = 1.0
        if len(set(amounts)) == 1:
            amount_score = 1.0
        elif stdev(amounts) / (sum(amounts) / len(amounts)) < 0.02 if len(amounts) > 2 else True:
            amount_score = 0.9
        else:
            amount_score = 0.3

        # Interval detection (step 3)
        dates = sorted([tx["date"] for tx in txs_sorted])
        intervals = []
        for i in range(1, len(dates)):
            d1 = datetime.fromisoformat(dates[i - 1]) if isinstance(dates[i - 1], str) else dates[i - 1]
            d2 = datetime.fromisoformat(dates[i]) if isinstance(dates[i], str) else dates[i]
            intervals.append((d2 - d1).days)

        interval_score = 0.0
        detected_cycle = "unknown"
        if intervals:
            mean_interval = sum(intervals) / len(intervals)
            if len(intervals) >= 2:
                try:
                    interval_std = stdev(intervals)
                except Exception:
                    interval_std = 0
                if interval_std < 2:
                    interval_score = 1.0
                elif interval_std < 5:
                    interval_score = 0.7
                else:
                    interval_score = 0.3
            else:
                interval_score = 0.5  # only one interval, tentative

            if 27 <= mean_interval <= 33:
                detected_cycle = "monthly"
            elif 6 <= mean_interval <= 8:
                detected_cycle = "weekly"
            elif 360 <= mean_interval <= 370:
                detected_cycle = "yearly"
            elif 85 <= mean_interval <= 95:
                detected_cycle = "quarterly"

        # Name match quality (step 4 partial — merchant normalisation)
        name_score = 0.7 if len(merchant_name) > 2 else 0.3

        # Composite confidence
        confidence = name_score * 0.3 + amount_score * 0.3 + interval_score * 0.4

        next_date = None
        if dates and detected_cycle != "unknown":
            last = datetime.fromisoformat(dates[-1]) if isinstance(dates[-1], str) else dates[-1]
            if detected_cycle == "monthly":
                next_date = last + timedelta(days=30)
            elif detected_cycle == "weekly":
                next_date = last + timedelta(days=7)
            elif detected_cycle == "yearly":
                next_date = last + timedelta(days=365)
            elif detected_cycle == "quarterly":
                next_date = last + timedelta(days=90)

        results.append({
            "merchant_name": merchant_name.title(),
            "raw_merchant": merchant_name,
            "amount": sum(amounts) / len(amounts),
            "billing_cycle": detected_cycle,
            "confidence": round(confidence, 3),
            "transaction_count": len(txs_sorted),
            "first_seen": dates[0] if isinstance(dates[0], str) else dates[0].isoformat(),
            "last_seen": dates[-1] if isinstance(dates[-1], str) else dates[-1].isoformat(),
            "next_billing_date": next_date.isoformat() if next_date else None,
        })

    return sorted(results, key=lambda x: x["confidence"], reverse=True)
