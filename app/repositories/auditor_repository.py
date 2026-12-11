"""Read-only database operations for auditors."""

from database import (
    get_audit_records_for_auditor,
    list_users_for_auditor,
)


def fetch_audit_records(acting_user_id, limit=None):
    return get_audit_records_for_auditor(
        acting_user_id,
        limit=limit,
    )


def fetch_users(acting_user_id):
    return list_users_for_auditor(acting_user_id)
