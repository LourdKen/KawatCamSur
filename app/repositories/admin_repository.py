"""Database operations for administrator management."""

from database import (
    approve_password_reset,
    delete_venue,
    get_audit_records,
    list_password_reset_requests,
    list_users,
    list_venues,
    reject_password_reset,
    set_user_active,
    set_user_role,
)


def fetch_users(admin_id):
    return list_users(admin_id)


def fetch_audit_records(admin_id, limit=None, account_id=None):
    return get_audit_records(
        admin_id,
        limit=limit,
        account_id=account_id,
    )


def fetch_password_reset_requests(admin_id):
    return list_password_reset_requests(admin_id)


def approve_reset(reset_id, admin_id):
    return approve_password_reset(reset_id, admin_id)


def reject_reset(reset_id, admin_id):
    return reject_password_reset(reset_id, admin_id)


def update_user_status(user_id, is_active, admin_id):
    return set_user_active(user_id, is_active, admin_id)


def update_user_role(user_id, new_role, admin_id):
    return set_user_role(user_id, new_role, admin_id)


def fetch_venues(status, admin_id):
    return list_venues(status=status, admin_id=admin_id)


def remove_venue(venue_id, admin_id):
    return delete_venue(venue_id, admin_id)
