import logging
import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from sqlalchemy import select
from fastapi.middleware.cors import CORSMiddleware
from slowapi.middleware import SlowAPIMiddleware

# Add _shared/ to path for i18n imports
from app.core._shared_path import setup_shared_path
setup_shared_path()
from _shared.i18n import t
from _shared.i18n_middleware import LocaleMiddleware

from app.api import auth, subscriptions, bills, alerts, optimization, analytics, budget, push, income, insurance, skills, tax
from app.core.database import engine, Base, async_session
from app.core.limiter import limiter
from app.core.middleware import SecurityHeadersMiddleware, RequestLoggingMiddleware
from app.core.logging import setup_logging
from app.config import settings

setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    if settings.environment == "production" and not settings.secret_key:
        raise RuntimeError("SUBSAI_SECRET_KEY must be set in production")
    if settings.environment == "production" and "sqlite" in settings.database_url:
        raise RuntimeError("SUBSAI_DATABASE_URL must be set to a real database in production")
    if settings.environment == "production" and settings.redis_password == "":
        import logging
        logging.getLogger(__name__).warning("Redis password not set in production. Set SUBSAI_REDIS_PASSWORD")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with async_session() as db:
        if os.getenv("SEED_DEMO_DATA", "1" if settings.environment == "development" else "0") == "1":
            await auth.ensure_demo_user(db)
            if settings.environment == "development":
                import logging as _logging
                _logging.getLogger(__name__).info(
                    "Demo account: phone=%s password=%s", settings.demo_phone, settings.demo_password
                )
    yield
    await engine.dispose()


app = FastAPI(
    title="SubsAI 订阅管家",
    description="AI驱动个人订阅管理 — 账单导入、订阅检测、优化建议、到期提醒",
    version="1.1.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.environment == "development" else None,
    redoc_url="/redoc" if settings.environment == "development" else None,
)
app.state.limiter = limiter
app.add_middleware(LocaleMiddleware)
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(SlowAPIMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

if settings.environment == "development":
    from prometheus_fastapi_instrumentator import Instrumentator
    Instrumentator().instrument(app).expose(app)


@app.middleware("http")
async def add_api_version(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-API-Version"] = "1.0.0"
    return response


from fastapi.responses import JSONResponse

from fastapi.exceptions import RequestValidationError


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    first_error = exc.errors()[0] if exc.errors() else {}
    loc = first_error.get("loc", ["body"])
    field = str(loc[-1]) if isinstance(loc[-1], int) else loc[-1]
    msg = first_error.get("msg", "Invalid input")
    return JSONResponse(status_code=422, content={"detail": f"{field}: {msg}"} if field != "body" else {"detail": msg})


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    rid = get_request_id()
    logging.getLogger(__name__).exception("Unhandled error [%s]: %s", rid, exc)
    return JSONResponse(
        status_code=500,
        content={"detail": t("errors.internal"), "request_id": rid},
    )


app.include_router(auth.router)
app.include_router(subscriptions.router)
app.include_router(bills.router)
app.include_router(alerts.router)
app.include_router(optimization.router)
app.include_router(analytics.router)
app.include_router(budget.router)
app.include_router(push.router)
app.include_router(income.router)
app.include_router(insurance.router)
app.include_router(skills.router)
app.include_router(tax.router)


@app.get("/health")
async def health():
    try:
        async with async_session() as s:
            await s.execute(select(1))
        db_status = "ok"
    except Exception:
        db_status = "error"
    return {"status": "ok", "database": db_status, "version": "1.0.0"}

if settings.environment == "development":

    @app.get("/health/ai")
    async def health_ai():
        return {"ai_available": bool(os.getenv("DASHSCOPE_API_KEY"))}
