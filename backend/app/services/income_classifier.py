"""AI income classifier — auto-categorize freelance income, detect patterns, forecast."""
from collections import defaultdict
from datetime import date, timedelta
from statistics import mean, stdev


def classify_income(description: str, amount: float, platform: str) -> dict:
    """Classify income transaction into category with confidence."""
    desc_lower = description.lower()

    categories = {
        "project": ["项目", "project", "开发", "设计", "外包", "freelance", "合同", "contract"],
        "ad": ["广告", "ad", "推广", "流量", "affiliate", "cpm", "cpc"],
        "sponsor": ["赞助", "sponsor", "捐赠", "donation", "支持"],
        "course_sale": ["课程", "course", "教程", "tutorial", "训练营", "workshop"],
        "salary": ["工资", "salary", "薪资", "月薪", "payroll"],
        "consulting": ["咨询", "consulting", "顾问", "策划"],
        "refund": ["退款", "refund", "退货", "返还"],
        "royalty": ["版税", "royalty", "授权", "license", "分成"],
    }

    matched = None
    for cat, keywords in categories.items():
        if any(kw in desc_lower for kw in keywords):
            matched = cat
            break

    if not matched:
        if amount < 100:
            matched = "other"
        elif amount > 10000:
            matched = "project"
        else:
            matched = "other"

    return {
        "category": matched,
        "confidence": 0.8 if matched != "other" else 0.3,
        "is_recurring": _detect_recurring(description),
        "tax_category": _tax_category(matched),
    }


def analyze_income_patterns(records: list[dict]) -> dict:
    """Analyze income records for patterns and insights."""
    if not records:
        return {"total_income": 0, "avg_monthly": 0, "trend": "stable", "top_sources": [], "insights": []}

    total = sum(r.get("amount", 0) for r in records)
    by_month = defaultdict(float)
    by_source = defaultdict(float)
    by_category = defaultdict(float)

    for r in records:
        month = str(r.get("transaction_at", ""))[:7]
        by_month[month] += r.get("amount", 0)
        by_source[r.get("source_platform", "unknown")] += r.get("amount", 0)
        by_category[r.get("category", "other")] += r.get("amount", 0)

    months = sorted(by_month.keys())
    monthly_amounts = [by_month[m] for m in months]

    # Trend
    trend = "stable"
    if len(monthly_amounts) >= 3:
        recent_avg = mean(monthly_amounts[-3:])
        earlier_avg = mean(monthly_amounts[:3])
        if recent_avg > earlier_avg * 1.15:
            trend = "rising"
        elif recent_avg < earlier_avg * 0.85:
            trend = "declining"

    # Top sources
    top_sources = sorted(by_source.items(), key=lambda x: x[1], reverse=True)[:5]

    # Insights
    insights = []
    if len(monthly_amounts) >= 3:
        volatility = stdev(monthly_amounts) / mean(monthly_amounts) if mean(monthly_amounts) > 0 else 0
        if volatility > 0.5:
            insights.append(f"收入波动较大(变异系数{volatility:.1%})，建议建立3-6个月应急储备")
        if trend == "declining":
            insights.append("收入呈下降趋势，建议拓展新的收入来源")
        elif trend == "rising":
            insights.append("收入增长趋势良好，关注是否有可持续性")

    top_cat = max(by_category, key=by_category.get) if by_category else "other"
    cat_pct = by_category[top_cat] / total * 100 if total > 0 else 0
    if cat_pct > 60:
        insights.append(f"收入来源集中在「{top_cat}」({cat_pct:.0f}%)，建议多元化")

    return {
        "total_income": round(total, 2),
        "avg_monthly": round(mean(monthly_amounts), 2) if monthly_amounts else 0,
        "month_count": len(months),
        "trend": trend,
        "top_sources": [{"name": k, "amount": round(v, 2)} for k, v in top_sources],
        "top_categories": [{"name": k, "amount": round(v, 2)} for k, v in sorted(by_category.items(), key=lambda x: x[1], reverse=True)],
        "insights": insights,
    }


def forecast_income(records: list[dict], months_ahead: int = 3) -> dict:
    """Simple income forecast based on historical patterns."""
    if not records:
        return {"forecast": [], "confidence": "low"}

    by_month = defaultdict(float)
    for r in records:
        month = str(r.get("transaction_at", ""))[:7]
        by_month[month] += r.get("amount", 0)

    amounts = list(by_month.values())
    if len(amounts) < 2:
        avg = amounts[0] if amounts else 0
    else:
        avg = mean(amounts)

    # Detect seasonality
    confidence = "medium" if len(amounts) >= 6 else "low"
    if len(amounts) >= 3:
        try:
            if stdev(amounts) / mean(amounts) < 0.2:
                confidence = "high"
        except Exception:
            pass

    today = date.today()
    forecast = []
    for i in range(1, months_ahead + 1):
        m = today + timedelta(days=30 * i)
        forecast.append({"month": m.strftime("%Y-%m"), "amount": round(avg, 2)})

    return {"forecast": forecast, "monthly_avg": round(avg, 2), "confidence": confidence}


def _detect_recurring(description: str) -> bool:
    """Detect if transaction description suggests recurring income."""
    recurring_keywords = ["月付", "订阅", "会员", "subscription", "monthly", "每"]
    return any(kw in description.lower() for kw in recurring_keywords)


def _tax_category(income_category: str) -> str:
    """Map income category to tax category."""
    mapping = {
        "project": "劳务报酬",
        "ad": "广告收入",
        "sponsor": "偶然所得",
        "course_sale": "稿酬/特许权",
        "salary": "工资薪金",
        "consulting": "咨询费",
        "refund": "非应税",
        "royalty": "特许权使用费",
        "other": "其他所得",
    }
    return mapping.get(income_category, "其他所得")
