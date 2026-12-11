
"""Cryptographic utility helpers for KawatCamSur."""

import hashlib
import hmac
import secrets


def hash_data(data):
    """Return the SHA-256 hash of a string or bytes."""
    if isinstance(data, str):
        data = data.encode("utf-8")

    if not isinstance(data, bytes):
        raise TypeError("Data must be a string or bytes.")

    return hashlib.sha256(data).hexdigest()

def verify_hash(data, expected_hash):
    """Compare data's SHA-256 hash with an expected hash."""
    if not isinstance(expected_hash, str):
        return False

    return hmac.compare_digest(
        hash_data(data),
        expected_hash,
    )

def generate_token(length=32):
    """Generate a cryptographically secure random token."""
    if not isinstance(length, int) or length < 16:
        raise ValueError("Token length must be at least 16 bytes.")

    return secrets.token_urlsafe(length)