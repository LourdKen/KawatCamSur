
import pytest

import database


@pytest.fixture
def test_users(tmp_path, monkeypatch):
    """Create an isolated database with one user and one administrator."""

    # Prevent tests from modifying the real project database.
    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test_kawatcamsur.db"
    )

    database.init_db()

    user_id = database.register_user(
        "normaluser",
        "user@example.com",
        "password123",
        "Normal User"
    )

    admin_id = database.register_user(
        "adminuser",
        "admin@example.com",
        "password123",
        "Admin User"
    )

    # Promote the second account to administrator.
    with database.get_connection() as conn:
        conn.execute(
            "UPDATE users SET role = 'admin' WHERE user_id = ?",
            (admin_id,)
        )

    return {
        "user_id": user_id,
        "admin_id": admin_id,
    }


def test_normal_user_cannot_access_admin_reports(test_users):
    with pytest.raises(PermissionError):
        database.list_users(test_users["user_id"])

    with pytest.raises(PermissionError):
        database.get_login_records(test_users["user_id"])


def test_admin_can_access_admin_reports(test_users):
    users = database.list_users(test_users["admin_id"])
    records = database.get_login_records(test_users["admin_id"])

    assert len(users) >= 2
    assert isinstance(records, list)


def test_normal_user_cannot_change_venue_status(test_users):
    with pytest.raises(PermissionError):
        database.set_venue_status(
            99999,
            "approved",
            test_users["user_id"]
        )


def test_normal_user_cannot_list_pending_venues(test_users):
    with pytest.raises(PermissionError):
        database.list_pending_venues(test_users["user_id"])


def test_normal_user_cannot_list_pending_venue_edits(test_users):
    with pytest.raises(PermissionError):
        database.list_pending_venue_edits(test_users["user_id"])


def test_normal_user_cannot_approve_venue_edit(test_users):
    with pytest.raises(PermissionError):
        database.approve_venue_edit(
            99999,
            test_users["user_id"]
        )


def test_normal_user_cannot_reject_venue_edit(test_users):
    with pytest.raises(PermissionError):
        database.reject_venue_edit(
            99999,
            test_users["user_id"]
        )


def test_admin_can_list_pending_venues(test_users):
    result = database.list_pending_venues(test_users["admin_id"])

    assert isinstance(result, list)


def test_admin_can_list_pending_venue_edits(test_users):
    result = database.list_pending_venue_edits(test_users["admin_id"])

    assert isinstance(result, list)


def test_admin_check_rejects_unknown_user():
    with pytest.raises(PermissionError):
        database.require_admin_user(999999)


def test_normal_user_cannot_directly_list_pending_venues(test_users):
    with pytest.raises(PermissionError):
        database.list_venues(
            status="pending",
            admin_id=test_users["user_id"],
        )


def test_normal_user_cannot_directly_list_rejected_venues(test_users):
    with pytest.raises(PermissionError):
        database.list_venues(
            status="rejected",
            admin_id=test_users["user_id"],
        )


def test_admin_can_directly_list_pending_venues(test_users):
    result = database.list_venues(
        status="pending",
        admin_id=test_users["admin_id"],
    )

    assert isinstance(result, list)


def test_invalid_venue_status_is_rejected():
    with pytest.raises(ValueError):
        database.list_venues(status="unknown")
