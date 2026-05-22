from __future__ import annotations

import base64
import hashlib
import hmac
import secrets
import time
from dataclasses import dataclass

HASH_NAME = "pbkdf2_sha256"
ITERATIONS = 390_000


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode("ascii")


def _unb64(data: str) -> bytes:
    return base64.urlsafe_b64decode(data.encode("ascii"))


def make_password_hash(password: str, *, salt: bytes | None = None) -> str:
    if not password:
        raise ValueError("Password must not be empty")
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)
    return f"{HASH_NAME}${ITERATIONS}${_b64(salt)}${digest.hex()}"


def verify_password(password: str, encoded: str) -> bool:
    try:
        algorithm, iterations_str, salt_b64, digest_hex = encoded.split("$", 3)
        if algorithm != HASH_NAME:
            return False
        iterations = int(iterations_str)
        salt = _unb64(salt_b64)
        expected = bytes.fromhex(digest_hex)
    except Exception:
        return False

    actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return hmac.compare_digest(actual, expected)


@dataclass(frozen=True)
class SessionData:
    username: str
    expires_at: int


def _sign(payload: str, secret_key: str) -> str:
    return hmac.new(secret_key.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()


def create_session_token(username: str, secret_key: str, ttl_seconds: int) -> str:
    expires_at = int(time.time()) + int(ttl_seconds)
    payload = _b64(f"{username}:{expires_at}".encode("utf-8"))
    signature = _sign(payload, secret_key)
    return f"{payload}.{signature}"


def read_session_token(token: str | None, secret_key: str) -> SessionData | None:
    if not token or "." not in token:
        return None
    payload, signature = token.rsplit(".", 1)
    expected_signature = _sign(payload, secret_key)
    if not hmac.compare_digest(signature, expected_signature):
        return None

    try:
        decoded = _unb64(payload).decode("utf-8")
        username, expires_str = decoded.rsplit(":", 1)
        expires_at = int(expires_str)
    except Exception:
        return None

    if expires_at < int(time.time()):
        return None
    return SessionData(username=username, expires_at=expires_at)
