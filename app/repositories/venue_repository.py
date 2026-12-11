
"""Database operations for sports venue data."""

from database import (
    add_venue,
    approve_venue_edit,
    get_or_create_sport,
    list_pending_venue_edits,
    list_pending_venues,
    list_venues,
    reject_venue_edit,
    set_venue_status,
)


def create_sport(name):
    """Create a sport or return its existing ID."""
    return get_or_create_sport(name)


def submit_venue(
    name,
    added_by,
    sport_ids,
    address=None,
    municipality=None,
    latitude=None,
    longitude=None,
    venue_type=None,
    description=None,
):
    """Submit a new venue for administrator approval."""
    return add_venue(
        name=name,
        added_by=added_by,
        sport_ids=sport_ids,
        address=address,
        municipality=municipality,
        latitude=latitude,
        longitude=longitude,
        venue_type=venue_type,
        description=description,
    )


def get_approved_venues(sport_id=None, municipality=None):
    """Retrieve approved venues."""
    return list_venues(
        sport_id=sport_id,
        municipality=municipality,
        status="approved",
    )


def update_venue_status(venue_id, status, admin_id):
    """Change a venue's status. Requires administrator authorization."""
    return set_venue_status(venue_id, status, admin_id)


def get_pending_venues(admin_id):
    """Retrieve pending venues. Requires administrator authorization."""
    return list_pending_venues(admin_id)


def get_pending_venue_edits(admin_id):
    """Retrieve pending venue edits. Requires administrator authorization."""
    return list_pending_venue_edits(admin_id)


def approve_edit(edit_id, admin_id):
    """Approve a pending venue edit."""
    return approve_venue_edit(edit_id, admin_id)


def reject_edit(edit_id, admin_id):
    """Reject a pending venue edit."""
    return reject_venue_edit(edit_id, admin_id)
