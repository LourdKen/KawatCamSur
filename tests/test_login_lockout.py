import pytest

import database


@pytest.fixture
def lockout_user(tmp_path, monkeypatch):
    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test_login_lockout.db",
    )

    database.init_db()

    user_id = database.register_user(
        "lockoutuser",
        "lockout@example.com",
        "password123",
        "Lockout User",
    )

    return user_id


def test_first_two_failed_attempts_are_rejected(lockout_user):
    assert database.authenticate_user(
        "lockoutuser", "wrongpassword"
    ) is None

    assert database.authenticate_user(
        "lockoutuser", "wrongpassword"
    ) is None

    with database.get_connection() as conn:
        row = conn.execute(
            "SELECT failed_login_attempts, locked_until "
            "FROM users WHERE user_id = ?",
            (lockout_user,),
        ).fetchone()

    assert row["failed_login_attempts"] == 2
    assert row["locked_until"] is None


def test_third_failed_attempt_locks_account(lockout_user):
    for _ in range(2):
        assert database.authenticate_user(
            "lockoutuser", "wrongpassword"
        ) is None

    with pytest.raises(database.LoginLockedError) as exc:
        database.authenticate_user("lockoutuser", "wrongpassword")

    assert exc.value.remaining_seconds == 300

    with database.get_connection() as conn:
        row = conn.execute(
            "SELECT failed_login_attempts, locked_until "
            "FROM users WHERE user_id = ?",
            (lockout_user,),
        ).fetchone()

    assert row["failed_login_attempts"] == 3
    assert row["locked_until"] is not None


def test_correct_password_is_rejected_during_lockout(lockout_user):
    for _ in range(2):
        database.authenticate_user("lockoutuser", "wrongpassword")

    with pytest.raises(database.LoginLockedError):
        database.authenticate_user("lockoutuser", "wrongpassword")

    with pytest.raises(database.LoginLockedError):
        database.authenticate_user("lockoutuser", "password123")


def test_expired_lockout_allows_login_and_resets_counter(lockout_user):
    for _ in range(2):
        database.authenticate_user("lockoutuser", "wrongpassword")

    with pytest.raises(database.LoginLockedError):
        database.authenticate_user("lockoutuser", "wrongpassword")

    with database.get_connection() as conn:
        conn.execute(
            """
            UPDATE users
            SET locked_until = '2000-01-01T00:00:00+00:00'
            WHERE user_id = ?
            """,
            (lockout_user,),
        )

    user = database.authenticate_user("lockoutuser", "password123")

    assert user is not None
    assert user["user_id"] == lockout_user

    with database.get_connection() as conn:
        row = conn.execute(
            "SELECT failed_login_attempts, locked_until "
            "FROM users WHERE user_id = ?",
            (lockout_user,),
        ).fetchone()

    assert row["failed_login_attempts"] == 0
    assert row["locked_until"] is None


def test_successful_login_resets_failed_attempts(lockout_user):
    database.authenticate_user("lockoutuser", "wrongpassword")
    database.authenticate_user("lockoutuser", "wrongpassword")

    user = database.authenticate_user("lockoutuser", "password123")

    assert user is not None

    with database.get_connection() as conn:
        row = conn.execute(
            "SELECT failed_login_attempts, locked_until "
            "FROM users WHERE user_id = ?",
            (lockout_user,),
        ).fetchone()

    assert row["failed_login_attempts"] == 0
    assert row["locked_until"] is None
