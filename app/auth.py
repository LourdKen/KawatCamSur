
"""Authentication and session helpers for KawatCamSur."""

from app.rbac import (
    has_permission,
    is_admin,
    require_permission,
    require_role,
)

from database import validate_user_session


def get_current_user(page):
    """Return the currently logged-in user, or None."""

    if page is None:
        return None

    data = page.data

    if not isinstance(data, dict):
        return None

    user = data.get("user")

    if not isinstance(user, dict):
        return None

    return user


def is_authenticated(page):
    """Check whether a user is logged in."""

    return get_current_user(page) is not None


def get_current_user_id(page):
    """Return the current user's ID."""

    user = get_current_user(page)

    if not user:
        return None

    return user.get("user_id")


def current_user_has_permission(page, permission):
    """Check whether the current user has a permission."""

    user = get_current_user(page)

    return has_permission(user, permission)


def require_current_user(page):
    """Require a valid, active database-backed session."""

    if page is None or not isinstance(page.data, dict):
        raise PermissionError(
            "You must log in to access this feature."
        )

    session_token = page.data.get("session_token")

    fresh_user = validate_user_session(session_token)

    if not fresh_user:
        page.data.pop("user", None)
        page.data.pop("session_token", None)

        raise PermissionError(
            "Your session is invalid, expired, or revoked. "
            "Please log in again."
        )

    # Refresh user data so account and role changes take effect.
    page.data["user"] = fresh_user

    return fresh_user


def require_current_permission(page, permission):
    """Require the current user to have a permission."""

    user = require_current_user(page)

    require_permission(user, permission)

    return user


def current_user_is_admin(page):
    """Check whether the current user is an administrator."""

    return is_admin(get_current_user(page))


def require_current_admin(page):
    """Require the current user to be an administrator."""

    user = require_current_user(page)

    require_role(user, "admin")

    return user