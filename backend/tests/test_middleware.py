"""Tests for security middleware and request logging."""
from starlette.testclient import TestClient
from starlette.requests import Request
from starlette.responses import JSONResponse
from app.core.middleware import SecurityHeadersMiddleware, RequestLoggingMiddleware


def test_security_headers_set():
    from fastapi import FastAPI
    app = FastAPI()
    app.add_middleware(SecurityHeadersMiddleware)

    @app.get("/test")
    async def test():
        return {"ok": True}

    with TestClient(app) as client:
        r = client.get("/test")
        assert r.headers["X-Content-Type-Options"] == "nosniff"
        assert r.headers["X-Frame-Options"] == "DENY"
        assert r.headers["X-XSS-Protection"] == "1; mode=block"
        assert r.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"
        assert "camera=()" in r.headers["Permissions-Policy"]


def test_csp_excludes_docs():
    from fastapi import FastAPI
    app = FastAPI(docs_url="/docs")
    app.add_middleware(SecurityHeadersMiddleware)

    @app.get("/test")
    async def test():
        return {"ok": True}

    with TestClient(app) as client:
        r = client.get("/docs")
        assert "Content-Security-Policy" not in r.headers


def test_csp_on_normal_paths():
    from fastapi import FastAPI
    app = FastAPI()
    app.add_middleware(SecurityHeadersMiddleware)

    @app.get("/api/data")
    async def data():
        return {"ok": True}

    with TestClient(app) as client:
        r = client.get("/api/data")
        assert "default-src" in r.headers["Content-Security-Policy"]


def test_request_logging_middleware():
    import logging
    from fastapi import FastAPI

    app = FastAPI()
    app.add_middleware(RequestLoggingMiddleware)

    @app.get("/ok")
    async def ok():
        return {"ok": True}

    @app.get("/fail")
    async def fail():
        raise ValueError("test error")

    with TestClient(app, raise_server_exceptions=False) as client:
        r = client.get("/ok")
        assert r.status_code == 200
        r = client.get("/fail")
        assert r.status_code == 500


def test_x_request_id_header():
    from fastapi import FastAPI

    app = FastAPI()
    app.add_middleware(RequestLoggingMiddleware)

    @app.get("/echo")
    async def echo():
        return {"ok": True}

    with TestClient(app) as client:
        r = client.get("/echo", headers={"X-Request-ID": "test-rid-123"})
        assert r.headers.get("X-Request-ID") is not None


def test_middleware_stack_order():
    from fastapi import FastAPI

    app = FastAPI()
    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(SecurityHeadersMiddleware)

    @app.get("/both")
    async def both():
        return {"ok": True}

    with TestClient(app) as client:
        r = client.get("/both")
        assert r.status_code == 200
        assert r.headers["X-Content-Type-Options"] == "nosniff"
        assert r.headers.get("X-Request-ID") is not None
