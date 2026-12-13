"""Emite el token firmado del Administrador (12 h) y el enlace al dashboard (PRINCIPIO-002).

Uso:  poetry run python scripts/issue_token.py
      poetry run python scripts/issue_token.py --horas 2
"""
import argparse
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.security import SCOPE_ADMIN, sign_token

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Emite un token de sesión firmado para el dashboard.")
    parser.add_argument("--horas", type=float, default=12, help="vigencia en horas (máximo 12)")
    parser.add_argument("--ui", default="http://localhost:8501", help="URL de la pantalla Streamlit")
    args = parser.parse_args()
    token = sign_token("admin-operaciones", SCOPE_ADMIN, ttl=timedelta(hours=args.horas))
    print("Token:", token)
    print("Enlace del dashboard:", f"{args.ui}/?token={token}")
