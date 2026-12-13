"""Tokens de sesión firmados, PIN del supervisor y hashes de cumplimiento.

- Los tokens son HMAC-SHA256 con vigencia máxima de 12 h (RN-007). El dashboard no tiene
  formulario usuario/contraseña (PRINCIPIO-002): se entra con un enlace que trae el token.
- El secreto NUNCA está en el código (PRINCIPIO-007): se toma de FACIAL_TOKEN_SECRET o, si
  no existe, se genera una vez en data/.token_secret (carpeta ignorada por git y por los agentes).
"""
import base64
import hashlib
import hmac
import json
import os
import secrets
from datetime import datetime, timedelta
from typing import Annotated

from fastapi import Depends, Header, HTTPException

from app import clock
from app.db import db_path

TOKEN_TTL = timedelta(hours=12)
SCOPE_ADMIN = "admin"            # Administrador de Operaciones / RRHH / DPO
SCOPE_SUPERVISOR = "supervisor"  # Supervisor de Ronda autenticado con PIN + biometría (M-10)
PIN_ITERATIONS = 200_000


def _secret() -> bytes:
    desde_entorno = os.environ.get("FACIAL_TOKEN_SECRET")
    if desde_entorno:
        return desde_entorno.encode("utf-8")
    archivo = db_path().parent / ".token_secret"
    if not archivo.exists():
        archivo.parent.mkdir(parents=True, exist_ok=True)
        archivo.write_text(secrets.token_hex(32), encoding="utf-8")
    return archivo.read_text(encoding="utf-8").strip().encode("utf-8")


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def sign_token(subject: str, scope: str, extra: dict | None = None,
               ttl: timedelta = TOKEN_TTL, now: datetime | None = None) -> str:
    """Emite un token `carga.firma` con expiración (exp en segundos UTC)."""
    if ttl > TOKEN_TTL:
        raise ValueError("La vigencia máxima de un token es 12 h (RN-007)")
    now = now or clock.utc_now()
    payload = {"sub": subject, "scope": scope, "exp": int((now + ttl).timestamp()), **(extra or {})}
    body = _b64(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    firma = _b64(hmac.new(_secret(), body.encode("ascii"), hashlib.sha256).digest())
    return f"{body}.{firma}"


def verify_token(token: str, scope: str, now: datetime | None = None) -> dict | None:
    """Devuelve la carga si la firma, el alcance y la vigencia son válidos; si no, None."""
    try:
        body, firma = token.split(".")
        esperada = _b64(hmac.new(_secret(), body.encode("ascii"), hashlib.sha256).digest())
        if not hmac.compare_digest(firma, esperada):
            return None
        payload = json.loads(_unb64(body))
    except (ValueError, json.JSONDecodeError):
        return None
    now = now or clock.utc_now()
    if payload.get("scope") != scope or payload.get("exp", 0) <= now.timestamp():
        return None
    return payload


def _bearer(authorization: str | None) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Falta el token de sesión (Authorization: Bearer)")
    return authorization.removeprefix("Bearer ").strip()


def require_admin(authorization: Annotated[str | None, Header()] = None) -> dict:
    payload = verify_token(_bearer(authorization), SCOPE_ADMIN)
    if payload is None:
        raise HTTPException(status_code=401, detail="Token de sesión inválido o expirado")
    return payload


def require_supervisor(authorization: Annotated[str | None, Header()] = None) -> dict:
    payload = verify_token(_bearer(authorization), SCOPE_SUPERVISOR)
    if payload is None:
        raise HTTPException(status_code=401, detail="Sesión de supervisor inválida o expirada")
    return payload


AdminSession = Annotated[dict, Depends(require_admin)]
SupervisorSession = Annotated[dict, Depends(require_supervisor)]


def hash_pin(pin: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", pin.encode("utf-8"), bytes.fromhex(salt), PIN_ITERATIONS).hex()


def check_pin(pin: str, salt: str, expected_hash: str) -> bool:
    return hmac.compare_digest(hash_pin(pin, salt), expected_hash)


def sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def worker_hash(worker_id: int, tenant_salt: str) -> str:
    """RN-033-D: seudónimo estable del trabajador para conservar la auditoría 5 años."""
    return sha256_hex(f"{worker_id}:{tenant_salt}")


def consent_hash(policy_version: str, worker_id: int, consent_timestamp: str) -> str:
    """RN-030: hash(policy_version + worker_id + consent_timestamp)."""
    return sha256_hex(f"{policy_version}|{worker_id}|{consent_timestamp}")


def mask_document(document_number: str) -> str:
    return "*" * max(len(document_number) - 3, 0) + document_number[-3:]


def mask_email(email: str) -> str:
    usuario, _, dominio = email.partition("@")
    return f"{usuario[:1]}***@{dominio}" if dominio else "***"
