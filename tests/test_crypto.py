import pytest

from app.crypto import hash_data, verify_hash, generate_token


def test_hash_data_accepts_string_and_bytes():
    assert hash_data("hello") == hash_data(b"hello")


def test_hash_data_rejects_invalid_input():
    with pytest.raises(TypeError):
        hash_data(123)


def test_verify_hash_accepts_correct_hash():
    expected = hash_data("KawatCamSur")
    assert verify_hash("KawatCamSur", expected)


def test_verify_hash_rejects_wrong_hash():
    expected = hash_data("original")
    assert not verify_hash("modified", expected)


def test_verify_hash_rejects_malformed_expected_hash():
    assert not verify_hash("hello", None)


def test_generate_token_returns_secure_token():
    token = generate_token()
    assert isinstance(token, str)
    assert len(token) > 0


def test_generate_token_rejects_short_length():
    with pytest.raises(ValueError):
        generate_token(15)


def test_generate_token_rejects_invalid_length():
    with pytest.raises(ValueError):
        generate_token("32")
