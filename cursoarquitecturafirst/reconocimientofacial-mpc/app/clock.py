"""Fuente de tiempo del servidor.

En producción el sello primario es el ntp_timestamp de un servidor NTP (RN-004). En este
MVP el reloj UTC del servidor simula ese sello; las pruebas lo reemplazan con monkeypatch
sobre `clock.utc_now` (por eso los módulos llaman `clock.utc_now()` y no lo importan suelto).
"""
from datetime import UTC, datetime


def utc_now() -> datetime:
    return datetime.now(UTC)


def to_iso(moment: datetime) -> str:
    """ISO 8601 en UTC con milisegundos y sufijo Z (formato del glosario, término 5)."""
    moment = moment.astimezone(UTC)
    return moment.strftime("%Y-%m-%dT%H:%M:%S.") + f"{moment.microsecond // 1000:03d}Z"


def parse_iso(text: str) -> datetime:
    return datetime.fromisoformat(text).astimezone(UTC)
