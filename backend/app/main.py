import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import select
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.middleware import SlowAPIMiddleware

from app.api import auth, subscriptions, bills, alerts, optimization
from app.core.database import engine, Base, async_session
from app.core.middleware import SecurityHeadersMiddleware, RequestLoggingMiddleware
from app.config import settings

limiter = Limiter(key_func=get_remote_address, default_limits=["60/minute"])


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with async_session() as db:
        await auth.ensure_demo_user(db)
    yield


app = FastAPI(title="subsai", version="1.0.0", lifespan=lifespan)
app.state.limiter = limiter
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(SlowAPIMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.environment == "development" else [],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_check():
    if settings.environment == "production" and settings.secret_key == "change-me-in-production":
        raise RuntimeError("SUBSAI_SECRET_KEY must be set in production")

app.include_router(auth.router)
app.include_router(subscriptions.router)
app.include_router(bills.router)
app.include_router(alerts.router)
app.include_router(optimization.router)


@app.get("/health")
async def health():
    try:
        async with async_session() as s:
            await s.execute(select(1))
        db_status = "ok"
    except Exception:
        db_status = "error"
    return {"status": "ok", "database": db_status, "version": "1.0.0"}

@app.get("/health/ai")
async def health_ai():
    return {"ai_available": bool(os.getenv("DASHSCOPE_API_KEY"))}
