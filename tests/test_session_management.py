import pytest

import database


@pytest.fixture
def session_users(tmp_path, monkeypatch):
    """Create isolated user and administrator accounts."""

    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test_sessions.db",
    )

    database.init_db()

    user_id = database.register_user(
        "sessionuser",
        "sessionuser@example.com",
        "password123",
        "Session User",
    )

    admin_id = database.register_user(
        "sessionadmin",
        "sessionadmin@example.com",
        "password123",
        "Session Admin",
    )

    with database.get_connection() as conn:
        conn.execute(
            "UPDATE users SET role = 'admin' WHERE user_id = ?",
            (admin_id,),
        )

    return {"user_id": user_id, "admin_id": admin_id}


def test_create_and_validate_session(session_users):
    token = database.create_user_session(session_users["user_id"])

    assert isinstance(token, str)
    assert len(token) > 20

    user = database.validate_user_session(token)

    assert user is not None
    assert user["user_id"] == session_users["user_id"]

    with database.get_connection() as conn:
        stored = conn.execute(
            "SELECT token_hash FROM user_sessions"
        ).fetchone()

    assert stored["token_hash"] != token


def test_invalid_session_token_is_rejected(session_users):
    assert database.validate_user_session("invalid-token") is None
    assert database.validate_user_session(None) is None


def test_revoked_session_is_rejected(session_users):
    token = database.create_user_session(session_users["user_id"])

    with database.get_connection() as conn:
        conn.execute(
            """
            UPDATE user_sessions
            SET revoked_at = datetime('now')
            WHERE user_id = ?
            """,
            (session_users["user_id"],),
        )

    assert database.validate_user_session(token) is None



def test_expired_session_is_rejected(session_users):
    token = database.create_user_session(session_users["user_id"])

    with database.get_connection() as conn:
        conn.execute(
            """
            UPDATE user_sessions
            SET expires_at = '2000-01-01 00:00:00'
            WHERE user_id = ?
            """,
            (session_users["user_id"],),
        )

    assert database.validate_user_session(token) is None

def test_admin_can_list_and_revoke_sessions(session_users):
    token = database.create_user_session(session_users["user_id"])

    sessions = database.list_user_sessions(session_users["admin_id"])

    assert len(sessions) == 1
    session_id = sessions[0]["session_id"]

    assert database.revoke_user_session(
        session_id,
        session_users["admin_id"],
    )

    assert database.validate_user_session(token) is None


def test_normal_user_cannot_list_or_revoke_sessions(session_users):
    token = database.create_user_session(session_users["user_id"])

    with pytest.raises(PermissionError):
        database.list_user_sessions(session_users["user_id"])

    with pytest.raises(PermissionError):
        database.revoke_user_sessions(
            session_users["user_id"],
            admin_id=session_users["user_id"],
        )

    assert database.validate_user_session(token) is not None


def test_deactivating_account_revokes_sessions(session_users):
    token = database.create_user_session(session_users["user_id"])

    database.set_user_active(
        session_users["user_id"],
        0,
        session_users["admin_id"],
    )

    assert database.validate_user_session(token) is None


def test_changing_user_role_revokes_sessions(session_users):
    token = database.create_user_session(session_users["user_id"])

    database.set_user_role(
        session_users["user_id"],
        "admin",
        session_users["admin_id"],
    )

    assert database.validate_user_session(token) is None
from types import SimpleNamespace

from app.auth import require_current_user


def test_auth_accepts_valid_database_session(session_users):
    token = database.create_user_session(session_users["user_id"])
    page = SimpleNamespace(
        data={
            "user": {"user_id": session_users["user_id"], "role": "admin"},
            "session_token": token,
        }
    )

    user = require_current_user(page)

    assert user["user_id"] == session_users["user_id"]
    assert page.data["user"]["role"] == "user"


def test_auth_rejects_revoked_session(session_users):
    token = database.create_user_session(session_users["user_id"])
    database.revoke_session_token(token)

    page = SimpleNamespace(
        data={
            "user": {"user_id": session_users["user_id"]},
            "session_token": token,
        }
    )

    with pytest.raises(PermissionError):
        require_current_user(page)

    assert "user" not in page.data
    assert "session_token" not in page.data


def test_auth_rejects_missing_session_token(session_users):
    page = SimpleNamespace(
        data={"user": {"user_id": session_users["user_id"]}}
    )

    with pytest.raises(PermissionError):
        require_current_user(page)

    assert "user" not in page.data

def test_inactive_account_cannot_create_session(session_users):
    user_id = session_users["user_id"]

    with database.get_connection() as conn:
        conn.execute(
            "UPDATE users SET is_active = 0 WHERE user_id = ?",
            (user_id,),
        )

    with pytest.raises(PermissionError):
        database.create_user_session(user_id)
