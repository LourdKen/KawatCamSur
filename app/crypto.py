
"""Cryptographic utility helpers for KawatCamSur."""

import hashlib
import hmac
import secrets
import os
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken
from dotenv import load_dotenv


# Load environment variables from the project's root .env file.
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

ENCRYPTED_PREFIX = "fernet$"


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


def _get_fernet():
    """Load the Fernet encryption key from the environment."""
    key = os.getenv("DATA_ENCRYPTION_KEY")

    if not key:
        raise RuntimeError(
            "DATA_ENCRYPTION_KEY is missing from the environment."
        )

    try:
        return Fernet(key.encode("utf-8"))
    except (ValueError, TypeError) as exc:
        raise RuntimeError(
            "DATA_ENCRYPTION_KEY is invalid."
        ) from exc


def encrypt_data(data):
    """Encrypt a string while preserving None and empty values."""
    if data is None or data == "":
        return data

    if not isinstance(data, str):
        raise TypeError("Data must be a string or None.")

    if data.startswith(ENCRYPTED_PREFIX):
        raise ValueError("Data is already marked as encrypted.")

    encrypted = _get_fernet().encrypt(data.encode("utf-8"))

    return ENCRYPTED_PREFIX + encrypted.decode("utf-8")


def decrypt_data(data):
    """Decrypt marked data and preserve legacy plaintext values."""
    if data is None or data == "":
        return data

    if not isinstance(data, str):
        raise TypeError("Data must be a string or None.")

    # Existing plaintext records remain readable.
    if not data.startswith(ENCRYPTED_PREFIX):
        return data

    encrypted = data[len(ENCRYPTED_PREFIX):]

    try:
        decrypted = _get_fernet().decrypt(
            encrypted.encode("utf-8")
        )
        return decrypted.decode("utf-8")
    except (InvalidToken, UnicodeDecodeError) as exc:
        raise ValueError(
            "Unable to decrypt data. Check the encryption key and stored value."
        ) from exc
