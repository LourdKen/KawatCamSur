import pytest

import database


@pytest.fixture
def audit_test_users(tmp_path, monkeypatch):
    """Create isolated accounts for Auditor access tests."""

    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test_auditor.db",
    )

    database.init_db()

    user_id = database.register_user(
        "normaluser",
        "user@example.com",
        "password123",
        "Normal User",
    )

    admin_id = database.register_user(
        "adminuser",
        "admin@example.com",
        "password123",
        "Admin User",
    )

    auditor_id = database.register_user(
        "auditoruser",
        "auditor@example.com",
        "password123",
        "Auditor User",
    )

    with database.get_connection() as conn:
        conn.execute(
            "UPDATE users SET role = 'admin' WHERE user_id = ?",
            (admin_id,),
        )
        conn.execute(
            "UPDATE users SET role = 'auditor' WHERE user_id = ?",
            (auditor_id,),
        )

    database.log_event(
        "test_audit_event",
        user_id=user_id,
        entity_type="user",
        entity_id=user_id,
        details="Auditor access test record",
    )

    return {
        "user_id": user_id,
        "admin_id": admin_id,
        "auditor_id": auditor_id,
    }


def test_auditor_can_view_audit_records(audit_test_users):
    records = database.get_audit_records_for_auditor(
        audit_test_users["auditor_id"],
        limit=None,
    )

    assert isinstance(records, list)
    assert any(
        record["action"] == "test_audit_event"
        for record in records
    )


def test_normal_user_cannot_view_auditor_records(audit_test_users):
    with pytest.raises(PermissionError):
        database.get_audit_records_for_auditor(
            audit_test_users["user_id"]
        )


def test_admin_cannot_use_auditor_only_function(audit_test_users):
    with pytest.raises(PermissionError):
        database.get_audit_records_for_auditor(
            audit_test_users["admin_id"]
        )


def test_auditor_cannot_use_admin_audit_function(audit_test_users):
    with pytest.raises(PermissionError):
        database.get_audit_records(
            audit_test_users["auditor_id"]
        )


def test_inactive_auditor_cannot_view_audit_records(audit_test_users):
    auditor_id = audit_test_users["auditor_id"]

    with database.get_connection() as conn:
        conn.execute(
            "UPDATE users SET is_active = 0 WHERE user_id = ?",
            (auditor_id,),
        )

    with pytest.raises(PermissionError):
        database.get_audit_records_for_auditor(auditor_id)


def test_auditor_rejects_invalid_limit(audit_test_users):
    with pytest.raises(ValueError):
        database.get_audit_records_for_auditor(
            audit_test_users["auditor_id"],
            limit=0,
        )

def test_auditor_without_database_permission_is_denied(audit_test_users):
    auditor_id = audit_test_users["auditor_id"]

    with database.get_connection() as conn:
        conn.execute("""
            DELETE FROM role_permissions
            WHERE role_id = (
                SELECT role_id FROM roles WHERE role_name = 'auditor'
            )
            AND permission_id = (
                SELECT permission_id FROM permissions
                WHERE permission_name = 'view_audit_logs'
            )
        """)

    with pytest.raises(PermissionError):
        database.get_audit_records_for_auditor(auditor_id)

    with pytest.raises(PermissionError):
        database.list_users_for_auditor(auditor_id)
