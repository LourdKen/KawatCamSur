"""Role-Based Access Control (RBAC) for KawatCamSur."""

from functools import wraps

# User roles
ROLE_USER = "user"
ROLE_ADMIN = "admin"
ROLE_AUDITOR = "auditor"
ROLE_SPORTS_ORGANIZER = "sports_organizer"

# Available permissions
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

# Permissions assigned to each role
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
    ROLE_ADMIN: PERMISSIONS.copy(),
}

def get_user_role(user):
    if not user:
        return None
    return user.get("role", ROLE_USER)

def is_admin(user):
    return get_user_role(user) == ROLE_ADMIN

def has_permission(user, permission):
    if not user:
        return False

    role = get_user_role(user)
    allowed_permissions = ROLE_PERMISSIONS.get(role, set())

    return permission in allowed_permissions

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

def get_user_permissions(user):
    if not user:
        return set()

    role = get_user_role(user)
    return ROLE_PERMISSIONS.get(role, set()).copy()
