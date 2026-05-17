"""AI-powered subscription optimization suggestions."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import Subscription
from .ai_client import chat


async def generate_optimizations(db: AsyncSession, user_id: str) -> list[dict]:
    """Generate AI optimization suggestions based on user's subscriptions."""
    result = await db.execute(
        select(Subscription).where(Subscription.user_id == user_id)
    )
    subs = result.scalars().all()

    if not subs:
        return [{"title": "开始管理订阅", "content": "导入银行账单或添加订阅，AI 将自动分析优化空间。", "priority": "info"}]

    sub_lines = []
    for s in subs:
        sub_lines.append(f"- {s.merchant_name}: ¥{s.amount:.2f}/{s.billing_cycle or '月'}, 状态={s.status}")
    sub_text = "\n".join(sub_lines)
    total = sum(s.amount for s in subs)

    prompt = f"""分析以下订阅清单，给出2-3条省钱优化建议（每条20-40字）：
{sub_text}
月度总支出=¥{total:.2f}
返回JSON: [{{"title":"...","content":"...","priority":"high|warning|info"}}]，title<10字，content具体可执行。只返回JSON。"""

    ai_result = chat(prompt, system="你是订阅优化顾问，帮助用户发现浪费、推荐更划算的方案。")
    if ai_result:
        import json
        try:
            raw = ai_result.strip()
            if raw.startswith("```"):
                raw = raw.split("\n", 1)[1].rsplit("\n```", 1)[0]
            return json.loads(raw)
        except (json.JSONDecodeError, KeyError):
            pass

    # Fallback
    suggestions = []
    unused = [s for s in subs if s.status == "active"]
    if len(unused) > 3:
        suggestions.append({"title": "减少订阅数量", "content": f"当前{len(unused)}个活跃订阅，核查是否有重复或低使用率服务。", "priority": "warning"})
    if total > 500:
        suggestions.append({"title": "年度订阅更省钱", "content": f"月支出¥{total:.0f}，年付通常可节省20-30%。", "priority": "info"})
    if not suggestions:
        suggestions.append({"title": "订阅管理良好", "content": "当前未发现明显优化空间，继续保持。", "priority": "info"})
    return suggestions
