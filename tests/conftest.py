import pytest
from cryptography.fernet import Fernet


@pytest.fixture(autouse=True)
def audit_hmac_test_key(monkeypatch):
    monkeypatch.setenv(
        "AUDIT_HMAC_KEY",
        "a" * 64,
    )


@pytest.fixture(autouse=True)
def data_encryption_test_key(monkeypatch):
    test_key = Fernet.generate_key().decode("ascii")
    monkeypatch.setenv("DATA_ENCRYPTION_KEY", test_key)
