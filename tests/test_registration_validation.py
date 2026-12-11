import pytest

import database


@pytest.fixture
def registration_db(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "registration.db")
    database.init_db()


def test_register_user_accepts_valid_email(registration_db):
    user_id = database.register_user(
        "validuser", "user@example.com", "password123", "Valid User"
    )
    assert user_id > 0


@pytest.mark.parametrize("email", [
    "invalid-email",
    "user@localhost",
    "user example@example.com",
    "user@example",
])
def test_register_user_rejects_invalid_email(registration_db, email):
    with pytest.raises(ValueError, match="email"):
        database.register_user(
            "testuser", email, "password123", "Test User"
        )


@pytest.mark.parametrize("field,value", [
    ("username", None),
    ("email", None),
    ("password", None),
    ("full_name", None),
])
def test_register_user_rejects_non_string_required_fields(
    registration_db, field, value
):
    values = {
        "username": "testuser",
        "email": "user@example.com",
        "password": "password123",
        "full_name": "Test User",
    }
    values[field] = value

    with pytest.raises(ValueError):
        database.register_user(**values)
