
"""Audit logging helpers for KawatCamSur."""

from database import log_event


def record_event(
    action,
    user_id=None,
    entity_type=None,
    entity_id=None,
    details=None,
):
    """Record an application event in the audit log."""
    if not action or not isinstance(action, str):
        raise ValueError("A valid action is required.")

    log_event(
        action=action,
        user_id=user_id,
        entity_type=entity_type,
        entity_id=entity_id,
        details=details,
    )
