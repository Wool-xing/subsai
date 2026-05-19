"""AI-powered bill parser — LLM extracts structured transactions from unstructured text.

Handles: bank SMS, email receipts, Alipay/WeChat screenshots (via OCR text),
CSV fallback. Uses DashScope LLM with structured output prompt.
"""

import json
import logging
from datetime import datetime

from app.services.ai_client import ask_ai

logger = logging.getLogger("subsai")

PARSE_PROMPT = """你是一个财务数据提取专家。从以下账单文本中提取所有支出交易记录。

文本:
{text}

请以JSON数组格式返回，每条记录包含:
- merchant: 商户名称 (必填)
- amount: 金额(正数,单位元) (必填)
- date: 交易日期 YYYY-MM-DD 格式 (必填)
- category: 分类 (subscription/餐饮/交通/购物/娱乐/居住/医疗/教育/其他)
- is_subscription: 是否可能为订阅服务 (true/false)
- billing_cycle: 如果是订阅, 周期 (monthly/yearly/weekly/quarterly/unknown)
- notes: 备注

只返回JSON数组, 不要其他文字。如果没有支出记录, 返回空数组 []。"""


async def parse_bill_with_ai(text: str, source_type: str = "text") -> list[dict]:
    """Parse bill text using AI. Falls back to CSV parser if AI unavailable."""
    if not text.strip():
        return []

    # Try AI parsing first
    try:
        prompt = PARSE_PROMPT.format(text=text[:3000])
        result = await ask_ai(prompt, max_tokens=2000)

        if result:
            result = result.strip()
            # Extract JSON from response (handle markdown wrapping)
            if result.startswith("```"):
                result = result.split("```")[1]
                if result.startswith("json"):
                    result = result[4:]
            transactions = json.loads(result)
            if isinstance(transactions, list):
                for tx in transactions:
                    tx["source"] = source_type
                    tx["parsed_by"] = "ai"
                logger.info("AI parsed %d transactions from %s", len(transactions), source_type)
                return transactions
    except (json.JSONDecodeError, Exception) as e:
        logger.warning("AI bill parsing failed: %s. Falling back to CSV.", e)

    # Fallback: try CSV parsing
    try:
        from app.services.bill_parser import parse_transactions
        return parse_transactions(source_type, text)
    except Exception:
        return []


async def classify_merchant(merchant_name: str) -> dict:
    """Use AI to classify a merchant and return category info."""
    prompt = f"""识别以下商户的类别和服务类型:

商户名: {merchant_name}

返回JSON: {{"category": "类别", "subcategory": "子类别", "is_subscription": true/false, "typical_billing": "monthly/yearly/one-time", "description": "简短描述"}}

类别可选: 视频娱乐/音乐音频/云存储/办公效率/阅读学习/游戏/健身健康/外卖快递/交通出行/金融/其他"""
    try:
        result = await ask_ai(prompt, max_tokens=200)
        if result:
            return json.loads(result.strip())
    except Exception:
        pass
    return {"category": "其他", "subcategory": "", "is_subscription": False, "typical_billing": "unknown", "description": ""}


async def analyze_bill_patterns(transactions: list[dict]) -> dict:
    """Analyze bill patterns for insights."""
    if not transactions:
        return {"total_spent": 0, "subscription_estimate": 0, "top_merchants": [], "insights": []}

    total = sum(tx.get("amount", 0) for tx in transactions)
    subscription_txs = [tx for tx in transactions if tx.get("is_subscription")]
    sub_total = sum(tx.get("amount", 0) for tx in subscription_txs)

    # Top merchants by spend
    from collections import Counter
    merchant_spend = Counter()
    for tx in transactions:
        merchant_spend[tx.get("merchant", "未知")] += tx.get("amount", 0)
    top = merchant_spend.most_common(5)

    insights = []
    if sub_total > 0:
        pct = round(sub_total / total * 100) if total > 0 else 0
        insights.append(f"订阅服务占总支出 {pct}%，共 ¥{sub_total:.2f}")
    if len(subscription_txs) >= 3:
        insights.append(f"检测到 {len(subscription_txs)} 笔订阅支出，建议检查是否有冗余订阅")
    if total > 1000:
        insights.append(f"月度支出 ¥{total:.2f} 偏高，建议分析消费结构优化")

    return {
        "total_spent": round(total, 2),
        "subscription_estimate": round(sub_total, 2),
        "transaction_count": len(transactions),
        "top_merchants": [{"name": m, "amount": round(a, 2)} for m, a in top],
        "insights": insights,
    }
