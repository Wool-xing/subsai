"""Subscription price tracker — market price reference, overpay detection.

Maintains reference prices for popular subscription services and detects
if user is paying above market rate.
"""

# Market reference prices (monthly in CNY, approximate as of 2026)
# Format: service_name: {plans: [{name, monthly_price, yearly_price, features}]}
MARKET_PRICES = {
    "netflix": {
        "category": "视频娱乐",
        "plans": [
            {"name": "Basic", "monthly": 58, "yearly": None, "features": "720p, 1设备"},
            {"name": "Standard", "monthly": 78, "yearly": None, "features": "1080p, 2设备"},
            {"name": "Premium", "monthly": 98, "yearly": None, "features": "4K, 4设备"},
        ],
        "cancel_url": "https://www.netflix.com/cancelplan",
        "cancel_steps": ["登录Netflix → 右上角头像 → 账户 → 取消会员资格 → 确认取消"],
    },
    "spotify": {
        "category": "音乐音频",
        "plans": [
            {"name": "Individual", "monthly": 10.99, "yearly": None, "features": "无广告, 单账号"},
            {"name": "Duo", "monthly": 14.99, "yearly": None, "features": "2账号"},
            {"name": "Family", "monthly": 17.99, "yearly": None, "features": "6账号"},
            {"name": "Student", "monthly": 5.99, "yearly": None, "features": "学生验证"},
        ],
        "cancel_url": "https://www.spotify.com/account",
        "cancel_steps": ["登录Spotify → 账户概览 → 更改计划 → 取消Premium → 确认"],
    },
    "icloud": {
        "category": "云存储",
        "plans": [
            {"name": "50GB", "monthly": 6, "yearly": None, "features": "50GB"},
            {"name": "200GB", "monthly": 21, "yearly": None, "features": "200GB, 家庭共享"},
            {"name": "2TB", "monthly": 68, "yearly": None, "features": "2TB, 家庭共享"},
        ],
        "cancel_url": "https://appleid.apple.com",
        "cancel_steps": ["设置 → Apple ID → iCloud → 管理储存空间 → 更改储存方案 → 降级"],
    },
    "chatgpt plus": {
        "category": "办公效率",
        "plans": [
            {"name": "Plus", "monthly": 20, "yearly": None, "features": "GPT-4, DALL-E"},
            {"name": "Pro", "monthly": 200, "yearly": None, "features": "无限使用, Sora"},
        ],
        "cancel_url": "https://chat.openai.com/account",
        "cancel_steps": ["ChatGPT → 设置 → 订阅 → 管理 → 取消方案"],
    },
    "youtube premium": {
        "category": "视频娱乐",
        "plans": [
            {"name": "Individual", "monthly": 22.99, "yearly": None, "features": "无广告, 后台播放"},
            {"name": "Family", "monthly": 35.99, "yearly": None, "features": "5账号"},
            {"name": "Student", "monthly": 13.99, "yearly": None, "features": "学生验证"},
        ],
        "cancel_url": "https://www.youtube.com/paid_memberships",
        "cancel_steps": ["YouTube → 头像 → 购买内容和会员资格 → 管理会员 → 取消"],
    },
    "microsoft 365": {
        "category": "办公效率",
        "plans": [
            {"name": "Personal", "monthly": 49, "yearly": 398, "features": "1人, 1TB"},
            {"name": "Family", "monthly": 65, "yearly": 498, "features": "6人, 6TB"},
        ],
        "cancel_url": "https://account.microsoft.com/services",
        "cancel_steps": ["Microsoft账户 → 服务与订阅 → 管理 → 取消订阅 → 确认"],
    },
    "amazon prime": {
        "category": "视频娱乐",
        "plans": [
            {"name": "Prime", "monthly": 25, "yearly": 288, "features": "视频+快递+音乐"},
        ],
        "cancel_url": "https://www.amazon.cn/gp/primecentral",
        "cancel_steps": ["Amazon → 账户 → Prime会员 → 管理 → 取消会员"],
    },
    "disney+": {
        "category": "视频娱乐",
        "plans": [
            {"name": "Standard", "monthly": 29, "yearly": 278, "features": "1080p, 2设备"},
            {"name": "Premium", "monthly": 39, "yearly": 378, "features": "4K, 4设备"},
        ],
        "cancel_url": "https://www.disneyplus.com/account",
        "cancel_steps": ["Disney+ → 头像 → 账户 → 订阅 → 取消订阅"],
    },
    "bilibili大会员": {
        "category": "视频娱乐",
        "plans": [
            {"name": "月度", "monthly": 25, "yearly": None},
            {"name": "年度", "monthly": None, "yearly": 168, "features": "年度约¥14/月"},
        ],
        "cancel_url": "https://account.bilibili.com/account/big/myPackage",
        "cancel_steps": ["B站 → 我的 → 大会员 → 管理 → 取消续费"],
    },
    "百度网盘": {
        "category": "云存储",
        "plans": [
            {"name": "SVIP", "monthly": 30, "yearly": 298, "features": "5TB, 极速下载"},
        ],
        "cancel_url": "https://pan.baidu.com/account/member",
        "cancel_steps": ["百度网盘 → 我的 → 会员中心 → 管理 → 取消自动续费"],
    },
}


def find_service(name: str) -> dict | None:
    """Find a service in market prices by fuzzy name match."""
    name_lower = name.lower().strip()
    for key, info in MARKET_PRICES.items():
        if key in name_lower or name_lower in key:
            return {"service_key": key, **info}
    return None


def check_price(merchant_name: str, user_amount: float, billing_cycle: str = "monthly") -> dict:
    """Compare user's price against market reference.

    Returns overpay detection result.
    """
    service = find_service(merchant_name)
    if not service:
        return {"found": False, "service": merchant_name, "message": "暂无该服务的市场价格参考数据"}

    user_monthly = user_amount if billing_cycle == "monthly" else (
        user_amount / 12 if billing_cycle == "yearly" else user_amount
    )

    plans = service.get("plans", [])
    match = None
    for plan in plans:
        plan_price = plan.get("monthly")
        if plan_price and abs(plan_price - user_monthly) < 5:
            match = plan
            break
        plan_yearly_monthly = (plan.get("yearly") or 0) / 12 if plan.get("yearly") else None
        if plan_yearly_monthly and abs(plan_yearly_monthly - user_monthly) < 5:
            match = plan
            break

    # Find cheapest plan for comparison
    cheapest = min(plans, key=lambda p: p.get("monthly") or (p.get("yearly") or 999) / 12) if plans else None

    overpay = False
    saving_opportunity = None

    if match and user_monthly > 0:
        market_price = match.get("monthly") or (match.get("yearly") or 0) / 12
        if market_price > 0 and user_monthly > market_price * 1.1:
            overpay = True
            saving = (user_monthly - market_price) * 12
            saving_opportunity = {
                "current_monthly": round(user_monthly, 2),
                "market_monthly": round(market_price, 2),
                "premium_pct": round((user_monthly / market_price - 1) * 100),
                "annual_saving": round(saving, 2),
                "matched_plan": match["name"],
            }
    elif cheapest and user_monthly > (cheapest.get("monthly") or 99) * 1.5:
        overpay = True

    yearly_saving = None
    if billing_cycle == "monthly":
        for plan in plans:
            if plan.get("yearly") and plan.get("monthly"):
                monthly_equiv = plan["yearly"] / 12
                if abs(plan["monthly"] - user_monthly) < 5:
                    yearly_saving = round((plan["monthly"] - monthly_equiv) * 12, 2)
                    break

    return {
        "found": True,
        "service": merchant_name,
        "market_service": service.get("service_key", ""),
        "category": service.get("category", ""),
        "user_monthly": round(user_monthly, 2),
        "billing_cycle": billing_cycle,
        "is_overpaying": overpay,
        "saving_opportunity": saving_opportunity,
        "yearly_saving_potential": yearly_saving,
        "cancel_info": {
            "url": service.get("cancel_url", ""),
            "steps": service.get("cancel_steps", []),
        },
        "available_plans": [{"name": p["name"], "monthly": p.get("monthly"), "yearly": p.get("yearly"), "features": p.get("features", "")} for p in plans],
    }


def check_all_subscriptions(subs: list) -> dict:
    """Check all user subscriptions for overpay and saving opportunities."""
    results = []
    total_monthly_overpay = 0
    total_yearly_saving = 0

    for sub in subs:
        r = check_price(
            sub.merchant_name if hasattr(sub, 'merchant_name') else sub.get('merchant_name', ''),
            sub.amount if hasattr(sub, 'amount') else sub.get('amount', 0),
            sub.billing_cycle if hasattr(sub, 'billing_cycle') else sub.get('billing_cycle', 'monthly'),
        )
        if r.get("found"):
            results.append(r)
            if r.get("saving_opportunity"):
                total_monthly_overpay += r["saving_opportunity"]["annual_saving"]
            if r.get("yearly_saving_potential"):
                total_yearly_saving += r["yearly_saving_potential"]

    return {
        "checked": len(results),
        "overpaying_count": sum(1 for r in results if r.get("is_overpaying")),
        "total_annual_overpay": round(total_monthly_overpay, 2),
        "total_yearly_saving": round(total_yearly_saving, 2),
        "details": results,
    }
