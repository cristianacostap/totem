"""Código de padres: protección de la configuración del tótem.

El código no se guarda en texto plano: PBKDF2-HMAC-SHA256 con sal y 200 000
iteraciones. Las sesiones viven en memoria y expiran; al reiniciar hay que
volver a entrar.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
import time
from pathlib import Path

STORE = Path(os.path.expanduser("~/.cache/totem/parent.json"))
ITERATIONS = 200_000
SESSION_TTL = 30 * 60

_sessions: dict[str, float] = {}


def _load() -> dict:
    try:
        data = json.loads(STORE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save(data: dict) -> None:
    STORE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STORE.with_suffix(".tmp")
    tmp.write_text(json.dumps(data), encoding="utf-8")
    os.chmod(tmp, 0o600)
    tmp.replace(STORE)


def _valid_code(code: str) -> bool:
    return isinstance(code, str) and code.isdigit() and 4 <= len(code) <= 8


def _hash(code: str, salt: bytes, iterations: int) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", code.encode("utf-8"), salt, iterations)


def configured() -> bool:
    data = _load()
    return bool(data.get("salt") and data.get("hash"))


def verify(code: str) -> bool:
    data = _load()
    if not configured():
        return False
    try:
        salt = bytes.fromhex(data["salt"])
        expected = bytes.fromhex(data["hash"])
        iterations = int(data.get("iterations", ITERATIONS))
    except (KeyError, ValueError, TypeError):
        return False
    return hmac.compare_digest(_hash(code, salt, iterations), expected)


def set_code(code: str, current: str | None = None, force: bool = False) -> None:
    if not _valid_code(code):
        raise ValueError("el código debe tener entre 4 y 8 dígitos")
    if configured() and not force:
        if current is None or not verify(current):
            raise ValueError("el código actual no es correcto")
    salt = os.urandom(16)
    data = {
        "salt": salt.hex(),
        "hash": _hash(code, salt, ITERATIONS).hex(),
        "iterations": ITERATIONS,
        "updated_at": int(time.time()),
    }
    _save(data)
    _sessions.clear()


def new_session() -> str:
    token = secrets.token_urlsafe(24)
    _sessions[token] = time.monotonic() + SESSION_TTL
    return token


def unlock(code: str) -> str | None:
    if not verify(code):
        return None
    return new_session()


def valid(token: str | None) -> bool:
    if not token or not configured():
        return False
    expiry = _sessions.get(token)
    if expiry is None:
        return False
    if expiry < time.monotonic():
        _sessions.pop(token, None)
        return False
    return True
