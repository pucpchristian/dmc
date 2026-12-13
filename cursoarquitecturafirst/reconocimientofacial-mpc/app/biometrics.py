"""Verificación biométrica 1:1 y cifrado de vectores faciales.

El rostro se captura en el dispositivo (ADR-001 de la arquitectura original): la App envía
liveness_score, client_match_score y, si lo desea, el face_embedding. El servidor re-verifica
contra el vector de referencia con similitud coseno (RN-001C).

Los vectores se guardan cifrados con AES-256-GCM usando una clave por trabajador (RN-009).
Revocar esa clave vuelve el vector ilegible: es el crypto-shred de RN-033-B.
"""
import json
import math
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

LIVENESS_MIN_SCORE = 0.95     # RN-001A
LIVENESS_MAX_MS = 5_000       # RN-001A
MATCH_MIN_SCORE = 0.92        # RN-001B
MAX_SCORE_DIFFERENCE = 0.05   # RN-001C
NONCE_BYTES = 12


def cosine_similarity(a: list[float], b: list[float]) -> float:
    if len(a) != len(b):
        raise ValueError("Los vectores deben tener la misma dimensión")
    norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    if norm == 0:
        raise ValueError("Un vector facial no puede ser nulo")
    return sum(x * y for x, y in zip(a, b)) / norm


def new_key() -> bytes:
    """Clave AES-256 (32 bytes) generada en el KMS simulado."""
    return AESGCM.generate_key(bit_length=256)


def encrypt_embedding(key: bytes, embedding: list[float]) -> bytes:
    nonce = os.urandom(NONCE_BYTES)
    return nonce + AESGCM(key).encrypt(nonce, json.dumps(embedding).encode("utf-8"), None)


def decrypt_embedding(key: bytes, blob: bytes) -> list[float]:
    nonce, ciphertext = blob[:NONCE_BYTES], blob[NONCE_BYTES:]
    return json.loads(AESGCM(key).decrypt(nonce, ciphertext, None))
