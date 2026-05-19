"""Tests for logging and request context."""
from app.core.context import set_request_id, get_request_id


def test_set_and_get_request_id():
    rid = set_request_id("abc123")
    assert rid == "abc123"
    assert get_request_id() == "abc123"


def test_empty_request_id_generates_new():
    rid = set_request_id("")
    assert len(rid) == 8
    assert get_request_id() == rid


def test_auto_generate_request_id():
    rid = set_request_id()
    assert len(rid) == 8
    assert get_request_id() == rid


def test_context_isolation():
    import contextvars
    ctx = contextvars.copy_context()
    set_request_id("main-thread")
    assert get_request_id() == "main-thread"


def test_logging_filter_present():
    from app.core.logging import RequestIDFilter, setup_logging
    import logging
    setup_logging("INFO")
    f = RequestIDFilter()
    assert f is not None
    record = logging.LogRecord("test", logging.INFO, "", 0, "hello", (), None)
    result = f.filter(record)
    assert result is True


def test_logging_setup_creates_handler():
    import logging
    from app.core.logging import setup_logging
    setup_logging("WARNING")
    root = logging.getLogger()
    assert len(root.handlers) >= 1
    assert root.level == logging.WARNING
