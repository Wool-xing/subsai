"""Pydantic response schemas for OpenAPI documentation."""
from datetime import datetime
from pydantic import BaseModel


# ── Health ──
class HealthResponse(BaseModel):
    status: str
    database: str
    version: str


class AIHealthResponse(BaseModel):
    ai_available: bool


# ── Auth ──
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: str
    phone: str | None = None
    email: str | None = None
    full_name: str | None = None
    created_at: datetime | None = None

    model_config = {"from_attributes": True}


# ── Subscription ──
class SubscriptionOut(BaseModel):
    id: str
    merchant_name: str
    amount: float
    currency: str
    billing_cycle: str
    next_billing_date: str | None = None
    payment_method: str | None = None
    confidence: float
    status: str
    icon_url: str | None = None
    cancel_page_url: str | None = None
    cancel_steps: dict | None = None
    created_at: datetime | None = None

    model_config = {"from_attributes": True}


class SubscriptionList(BaseModel):
    items: list[SubscriptionOut]
    total: int
    page: int
    page_size: int


# ── Billing ──
class BillOut(BaseModel):
    id: str
    subscription_id: str
    amount: float
    billed_at: datetime
    raw_transaction_data: dict | None = None

    model_config = {"from_attributes": True}


class BillDashboard(BaseModel):
    total_spent: float
    monthly_breakdown: dict
    recent_bills: list[BillOut]
    next_month_estimate: float
    potential_savings: float
    optimization_count: int
    unread_alerts: int


class ParseTextResponse(BaseModel):
    merchant_name: str | None = None
    amount: float | None = None
    billing_cycle: str | None = None
    raw_text: str


# ── Optimization ──
class OptimizationOut(BaseModel):
    id: str
    subscription_id: str
    suggestion_type: str
    title: str
    description: str
    potential_savings: float
    action_url: str | None = None
    is_dismissed: bool
    created_at: datetime | None = None

    model_config = {"from_attributes": True}


class OptimizationList(BaseModel):
    items: list[OptimizationOut]
    total: int
    page: int
    page_size: int


# ── Alert ──
class AlertOut(BaseModel):
    id: str
    subscription_id: str | None = None
    alert_type: str
    title: str
    body: str
    is_read: bool
    created_at: datetime | None = None

    model_config = {"from_attributes": True}


class AlertList(BaseModel):
    items: list[AlertOut]
    total: int
    page: int
    page_size: int


# ── Common ──
class OkResponse(BaseModel):
    ok: bool = True


class ErrorResponse(BaseModel):
    detail: str
    type: str | None = None
