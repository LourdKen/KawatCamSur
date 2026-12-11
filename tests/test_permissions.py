
import pytest

from app.rbac import (
    PERMISSIONS,
    ROLE_ADMIN,
    ROLE_AUDITOR,
    ROLE_PERMISSIONS,
    ROLE_SPORTS_ORGANIZER,
    ROLE_USER,
    get_user_permissions,
    has_permission,
    is_admin,
    require_permission,
    require_role,
)


@pytest.fixture
def normal_user():
    return {
        "user_id": 1,
        "username": "sample_user",
        "role": ROLE_USER,
    }


@pytest.fixture
def admin_user():
    return {
        "user_id": 2,
        "username": "sample_admin",
        "role": ROLE_ADMIN,
    }


def test_normal_user_has_basic_permissions(normal_user):
    assert has_permission(normal_user, "view_dashboard")
    assert has_permission(normal_user, "find_partners")
    assert has_permission(normal_user, "submit_venue")


def test_normal_user_cannot_access_admin_features(normal_user):
    assert not has_permission(normal_user, "manage_users")
    assert not has_permission(normal_user, "review_venues")
    assert not has_permission(normal_user, "view_audit_logs")


def test_admin_has_admin_permissions(admin_user):
    assert is_admin(admin_user)
    assert has_permission(admin_user, "manage_users")
    assert has_permission(admin_user, "review_venues")
    assert not has_permission(admin_user, "view_audit_logs")


def test_user_cannot_require_admin_permission(normal_user):
    with pytest.raises(PermissionError):
        require_permission(normal_user, "manage_users")


def test_admin_can_require_admin_permission(admin_user):
    assert require_permission(admin_user, "manage_users")


def test_require_role_rejects_wrong_role(normal_user):
    with pytest.raises(PermissionError):
        require_role(normal_user, ROLE_ADMIN)


def test_require_role_accepts_correct_role(admin_user):
    assert require_role(admin_user, ROLE_ADMIN)


def test_empty_user_has_no_permissions():
    assert not has_permission(None, "view_dashboard")
    assert get_user_permissions(None) == set()


def test_unknown_role_has_no_permissions():
    unknown_user = {
        "user_id": 3,
        "username": "unknown",
        "role": "moderator",
    }

    assert get_user_permissions(unknown_user) == set()

@pytest.mark.parametrize(
    "role",
    [ROLE_USER, ROLE_ADMIN, ROLE_AUDITOR, ROLE_SPORTS_ORGANIZER],
)
@pytest.mark.parametrize("permission", sorted(PERMISSIONS))
def test_complete_role_permission_matrix(role, permission):
    user = {
        "user_id": 10,
        "username": f"test_{role}",
        "role": role,
    }

    expected = permission in ROLE_PERMISSIONS[role]

    assert has_permission(user, permission) is expected

    if expected:
        assert require_permission(user, permission) is True
    else:
        with pytest.raises(PermissionError):
            require_permission(user, permission)



def test_database_permission_changes_take_effect(monkeypatch, tmp_path):
    import database

    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "rbac_test.db",
    )
    database.init_db(seed_sports=False)

    user = {
        "user_id": 10,
        "username": "database_test_user",
        "role": ROLE_USER,
    }

    assert has_permission(user, "view_dashboard")

    with database.get_connection() as conn:
        conn.execute("""
            DELETE FROM role_permissions
            WHERE role_id = (
                SELECT role_id FROM roles WHERE role_name = 'user'
            )
            AND permission_id = (
                SELECT permission_id
                FROM permissions
                WHERE permission_name = 'view_dashboard'
            )
        """)

    assert not has_permission(user, "view_dashboard")

    with pytest.raises(PermissionError):
        require_permission(user, "view_dashboard")
