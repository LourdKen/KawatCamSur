"""Role-Based Access Control (RBAC) for KawatCamSur."""

import sqlite3
from functools import wraps

# User roles
ROLE_USER = "user"
ROLE_ADMIN = "admin"
ROLE_AUDITOR = "auditor"
ROLE_SPORTS_ORGANIZER = "sports_organizer"

# Available permissions (reference constants)
PERMISSIONS = {
    "view_dashboard",
    "view_venues",
    "manage_own_profile",
    "find_partners",
    "create_partner_post",
    "submit_venue",
    "review_venues",
    "manage_users",
    "view_audit_logs",
    "view_sports_events",
    "create_sports_events",
    "manage_own_sports_events",
}

# Default permission matrix retained for compatibility and reference.
# Runtime authorization reads assignments from the database.
ROLE_PERMISSIONS = {
    ROLE_USER: {
        "view_dashboard",
        "view_venues",
        "view_sports_events",
        "manage_own_profile",
        "find_partners",
        "create_partner_post",
        "submit_venue",
    },
    ROLE_AUDITOR: {
        "view_dashboard",
        "view_audit_logs",
    },
    ROLE_SPORTS_ORGANIZER: {
        "view_dashboard",
        "view_venues",
        "manage_own_profile",
        "view_sports_events",
        "create_sports_events",
        "manage_own_sports_events",
    },
    ROLE_ADMIN: PERMISSIONS - {"view_audit_logs"},
}

def get_user_role(user):
    if not user:
        return None
    return user.get("role", ROLE_USER)

def is_admin(user):
    return get_user_role(user) == ROLE_ADMIN

def get_user_permissions(user):
    """Return permissions assigned to the user's role in the database."""
    if not user:
        return set()

    role = get_user_role(user)
    if not role:
        return set()

    # Import locally to avoid unnecessary module-level coupling.
    from database import get_connection

    try:
        with get_connection() as conn:
            rows = conn.execute(
                """
                SELECT p.permission_name
                FROM roles r
                JOIN role_permissions rp
                    ON rp.role_id = r.role_id
                JOIN permissions p
                    ON p.permission_id = rp.permission_id
                WHERE r.role_name = ?
                """,
                (role,),
            ).fetchall()

        return {row["permission_name"] for row in rows}

    except sqlite3.Error:
        # Fail closed if RBAC data cannot be read.
        return set()

def has_permission(user, permission):
    if not user or not permission:
        return False

    return permission in get_user_permissions(user)

def require_permission(user, permission):
    if not has_permission(user, permission):
        raise PermissionError(
            f"Access denied. Required permission: {permission}"
        )
    return True

def require_role(user, role):
    if not user or get_user_role(user) != role:
        raise PermissionError(
            f"Access denied. Required role: {role}"
        )
    return True

def permission_required(permission):
    def decorator(function):
        @wraps(function)
        def wrapper(user, *args, **kwargs):
            require_permission(user, permission)
            return function(user, *args, **kwargs)
        return wrapper
    return decorator
