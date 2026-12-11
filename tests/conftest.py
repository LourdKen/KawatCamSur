import pytest


@pytest.fixture(autouse=True)
def audit_hmac_test_key(monkeypatch):
    monkeypatch.setenv(
        "AUDIT_HMAC_KEY",
        "a" * 64,
    )
