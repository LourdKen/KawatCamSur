
"""Authentication and session helpers for KawatCamSur."""

from app.rbac import (
    has_permission,
    is_admin,
    require_permission,
    require_role,
)

from database import get_user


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
    """Require an authenticated and active user."""

    user = get_current_user(page)

    if not user:
        raise PermissionError(
            "You must log in to access this feature."
        )

    fresh_user = get_user(user.get("user_id"))

    if not fresh_user or not fresh_user.get("is_active", 1):
        if isinstance(page.data, dict):
            page.data.pop("user", None)

        raise PermissionError(
            "Your account is inactive or no longer exists. "
            "Please contact an administrator."
        )

    # Refresh session data so role changes also take effect.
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