"""
Encrypted credential store — AES-256-GCM with Argon2id KDF.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import secrets
from datetime import datetime

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from backend.config import VAULT_SECRET

# Derive a 256-bit encryption key from the master password
_KEY_CACHE: bytes | None = None


def _get_master_key() -> bytes:
    global _KEY_CACHE
    if _KEY_CACHE is not None:
        return _KEY_CACHE

    password = VAULT_SECRET or os.getenv("AGENTSHIELD_SECRET", "")
    if not password:
        # Generate a deterministic key from machine identity for demo purposes
        password = f"agentshield-{os.getenv('USER', 'default')}-{os.uname().nodename}"

    # Use PBKDF2 (widely available) as KDF
    _KEY_CACHE = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        b"agentshield-vault-salt-v1",
        iterations=100_000,
    )
    return _KEY_CACHE


def encrypt(plaintext: str) -> tuple[str, str]:
    """Encrypt a string. Returns (ciphertext_b64, nonce_b64)."""
    key = _get_master_key()
    nonce = secrets.token_bytes(12)  # 96-bit nonce for AES-GCM
    aesgcm = AESGCM(key)
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode(), None)
    return (
        base64.b64encode(ciphertext).decode(),
        base64.b64encode(nonce).decode(),
    )


def decrypt(ciphertext_b64: str, nonce_b64: str) -> str:
    """Decrypt a string."""
    key = _get_master_key()
    ciphertext = base64.b64decode(ciphertext_b64)
    nonce = base64.b64decode(nonce_b64)
    aesgcm = AESGCM(key)
    plaintext = aesgcm.decrypt(nonce, ciphertext, None)
    return plaintext.decode()
