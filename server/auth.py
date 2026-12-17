import hashlib
import hmac
import os
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException, Request, Response

from . import config
from .db import connect

COOKIE = "aurasync_session"


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1, dklen=32)
    return f"scrypt${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _, salt, digest = stored.split("$")
        check = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=2**14, r=8, p=1, dklen=32)
        return hmac.compare_digest(check.hex(), digest)
    except ValueError:
        return False


def _token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def start_session(request: Request, response: Response, user_id) -> None:
    token = secrets.token_urlsafe(32)
    expires = datetime.now(timezone.utc) + timedelta(days=config.SESSION_DAYS)
    with connect() as conn:
        conn.execute("insert into sessions (token_hash, user_id, expires_at) values (%s, %s, %s)", (_token_hash(token), user_id, expires))
    secure = request.headers.get("x-forwarded-proto", request.url.scheme) == "https"
    response.set_cookie(COOKIE, token, max_age=config.SESSION_DAYS * 86400, httponly=True, samesite="lax", secure=secure, path="/")


def end_session(request: Request, response: Response) -> None:
    token = request.cookies.get(COOKIE)
    if token:
        with connect() as conn:
            conn.execute("delete from sessions where token_hash = %s", (_token_hash(token),))
    response.delete_cookie(COOKIE, path="/")


def optional_user(request: Request) -> dict | None:
    token = request.cookies.get(COOKIE)
    if not token:
        return None
    with connect() as conn:
        return conn.execute(
            "select u.id, u.name, u.email from sessions s join users u on u.id = s.user_id "
            "where s.token_hash = %s and s.expires_at > now()", (_token_hash(token),),
        ).fetchone()


def require_user(user: dict | None = Depends(optional_user)) -> dict:
    if not user:
        raise HTTPException(401, "Please sign in")
    return user


def same_site_request(request: Request) -> None:
    """Blocks cross-site form posts: state-changing calls must come from our own scripts."""
    if request.headers.get("x-aurasync") != "1":
        raise HTTPException(403, "Missing request header")


def client_subject(request: Request) -> str:
    ip = (request.headers.get("x-forwarded-for") or (request.client.host if request.client else "")).split(",")[0].strip()
    return "ip:" + hashlib.sha256(f"{config.AUTH_SECRET}:{ip}".encode()).hexdigest()[:32]
