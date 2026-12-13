"""Aplica los pasos vencidos de retención y crypto-shred (RN-033-A…C, RN-035).

Uso:  poetry run python scripts/apply_retention.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.compliance import apply_retention
from app.db import connect

if __name__ == "__main__":
    con = connect()
    try:
        resultado = apply_retention(con)
    finally:
        con.close()
    print(f"Claves revocadas: {resultado['keys_revoked']} | Vectores eliminados: {resultado['embeddings_purged']}")
