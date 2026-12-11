import pytest

import database


@pytest.fixture
def reset_users(tmp_path, monkeypatch):
    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test_password_reset.db",
    )

    database.init_db()

    user_id = database.register_user(
        "resetuser",
        "reset@example.com",
        "oldpassword123",
        "Reset User",
    )

    admin_id = database.register_user(
        "resetadmin",
        "admin@example.com",
        "adminpassword123",
        "Reset Admin",
    )

    with database.get_connection() as conn:
        conn.execute(
            "UPDATE users SET role = 'admin' WHERE user_id = ?",
            (admin_id,),
        )

    return {
        "user_id": user_id,
        "admin_id": admin_id,
    }


def create_approved_reset(reset_users):
    assert database.request_password_reset("reset@example.com")

    with database.get_connection() as conn:
        request = conn.execute(
            """
            SELECT reset_id
            FROM password_reset_requests
            WHERE user_id = ?
            """,
            (reset_users["user_id"],),
        ).fetchone()

    return database.approve_password_reset(
        request["reset_id"],
        reset_users["admin_id"],
    )


def test_valid_password_reset_and_token_cannot_be_reused(reset_users):
    token = create_approved_reset(reset_users)

    assert database.complete_password_reset(
        token,
        "newpassword123",
    )

    with database.get_connection() as conn:
        stored_hash = conn.execute(
            "SELECT password_hash FROM users WHERE user_id = ?",
            (reset_users["user_id"],),
        ).fetchone()["password_hash"]

        request = conn.execute(
            """
            SELECT status, token_hash
            FROM password_reset_requests
            WHERE user_id = ?
            """,
            (reset_users["user_id"],),
        ).fetchone()

    assert database._verify_password("newpassword123", stored_hash)
    assert request["status"] == "used"
    assert request["token_hash"] is None

    assert not database.complete_password_reset(
        token,
        "anotherpassword123",
    )


def test_invalid_password_reset_token_is_rejected(reset_users):
    assert not database.complete_password_reset(
        "invalid-recovery-token",
        "newpassword123",
    )


def test_expired_password_reset_token_is_rejected(reset_users):
    token = create_approved_reset(reset_users)

    with database.get_connection() as conn:
        conn.execute(
            """
            UPDATE password_reset_requests
            SET expires_at = '2000-01-01 00:00:00'
            WHERE user_id = ?
            """,
            (reset_users["user_id"],),
        )

    assert not database.complete_password_reset(
        token,
        "newpassword123",
    )


def test_unknown_email_cannot_create_password_reset_request(reset_users):
    assert not database.request_password_reset(
        "unknown@example.com"
    )


def test_short_new_password_is_rejected(reset_users):
    token = create_approved_reset(reset_users)

    with pytest.raises(ValueError):
        database.complete_password_reset(token, "short")
