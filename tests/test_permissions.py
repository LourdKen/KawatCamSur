
import pytest

from app.rbac import (
    ROLE_USER,
    ROLE_ADMIN,
    has_permission,
    is_admin,
    require_permission,
    require_role,
    get_user_permissions,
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
    assert has_permission(admin_user, "view_audit_logs")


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
