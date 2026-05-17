"""Parse bill data from Alipay/WeChat CSVs, bank CSVs, PDFs."""
import csv
import io
from datetime import datetime


def parse_alipay_csv(content: str) -> list[dict]:
    """Parse Alipay transaction export CSV."""
    reader = csv.DictReader(io.StringIO(content))
    transactions = []
    for row in reader:
        amount_str = row.get("金额", row.get("amount", "0")).replace("¥", "").replace(",", "").strip()
        try:
            amount = abs(float(amount_str))
        except (ValueError, TypeError):
            amount = 0.0

        # Skip income rows
        if row.get("收/支", row.get("type", "")) in ("收入", "income"):
            continue

        date_str = row.get("交易时间", row.get("date", ""))
        try:
            date = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S").date().isoformat()
        except ValueError:
            try:
                date = datetime.strptime(date_str, "%Y-%m-%d").date().isoformat()
            except ValueError:
                date = date_str

        transactions.append({
            "merchant": row.get("交易对方", row.get("merchant", "")),
            "amount": amount,
            "date": str(date),
            "source": "alipay",
            "description": row.get("商品说明", row.get("description", "")),
        })
    return transactions


def parse_wechat_csv(content: str) -> list[dict]:
    """Parse WeChat Pay transaction export CSV."""
    reader = csv.DictReader(io.StringIO(content))
    transactions = []
    for row in reader:
        amount_str = row.get("金额(元)", row.get("amount", "0")).replace("¥", "").replace(",", "").strip()
        try:
            amount = abs(float(amount_str))
        except (ValueError, TypeError):
            continue

        if row.get("收/支", row.get("type", "")) == "收入":
            continue

        date_str = row.get("交易时间", row.get("date", ""))
        try:
            date = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S").date().isoformat()
        except ValueError:
            date = date_str

        transactions.append({
            "merchant": row.get("交易对方", row.get("merchant", "")),
            "amount": amount,
            "date": str(date),
            "source": "wechat",
            "description": row.get("商品", row.get("description", "")),
        })
    return transactions


def parse_bank_csv(content: str) -> list[dict]:
    """Generic bank CSV parser — tries common column mappings."""
    reader = csv.DictReader(io.StringIO(content))
    transactions = []
    for row in reader:
        for amt_col in ("金额", "交易金额", "amount", "Amount", "交易金额(元)"):
            if amt_col in row:
                try:
                    amount = abs(float(row[amt_col].replace("¥", "").replace(",", "").strip()))
                    break
                except (ValueError, TypeError):
                    continue
        else:
            continue

        for date_col in ("交易日期", "记账日期", "date", "Date", "交易时间"):
            if date_col in row:
                date_str = row[date_col]
                for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y%m%d", "%m/%d/%Y"):
                    try:
                        date = datetime.strptime(date_str, fmt).date().isoformat()
                        break
                    except ValueError:
                        continue
                else:
                    date = date_str
                break
        else:
            date = ""

        for merchant_col in ("交易对方", "商户名称", "merchant", "Merchant", "交易摘要", "摘要"):
            if merchant_col in row and row[merchant_col].strip():
                merchant = row[merchant_col].strip()
                break
        else:
            merchant = ""

        transactions.append({
            "merchant": merchant,
            "amount": amount,
            "date": date,
            "source": "bank",
            "description": row.get("摘要", row.get("description", "")),
        })
    return transactions


def parse_transactions(source_type: str, content: str) -> list[dict]:
    parsers = {
        "alipay": parse_alipay_csv,
        "wechat": parse_wechat_csv,
        "bank": parse_bank_csv,
    }
    parser = parsers.get(source_type)
    if not parser:
        raise ValueError(f"Unsupported source type: {source_type}")
    return parser(content)
