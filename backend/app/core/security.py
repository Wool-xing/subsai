import time
from datetime import datetime, timezone, timedelta

import bcrypt
import jwt

from app.config import settings

# In-memory token blacklist (production should use Redis)
_token_blacklist: set[str] = set()
_token_blacklist_expiry: dict[str, float] = {}


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


def create_access_token(user_id: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_minutes)
    return jwt.encode(
        {"sub": user_id, "exp": expire, "type": "access"},
        settings.secret_key,
        algorithm=settings.jwt_algorithm,
    )


def create_refresh_token(user_id: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days)
    return jwt.encode(
        {"sub": user_id, "exp": expire, "type": "refresh"},
        settings.secret_key,
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(token: str) -> str | None:
    if is_blacklisted(token):
        return None
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
        if payload.get("type") != "access":
            return None
        return payload.get("sub")
    except jwt.PyJWTError:
        return None


def decode_refresh_token(token: str) -> str | None:
    if is_blacklisted(token):
        return None
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
        if payload.get("type") != "refresh":
            return None
        return payload.get("sub")
    except jwt.PyJWTError:
        return None


def blacklist_token(token: str) -> None:
    _token_blacklist.add(token)
    _token_blacklist_expiry[token] = time.time() + (settings.refresh_token_expire_days * 86400)


def is_blacklisted(token: str) -> bool:
    _cleanup_blacklist()
    return token in _token_blacklist


def _cleanup_blacklist() -> None:
    now = time.time()
    expired = [t for t, exp in _token_blacklist_expiry.items() if exp < now]
    for t in expired:
        _token_blacklist.discard(t)
        del _token_blacklist_expiry[t]
