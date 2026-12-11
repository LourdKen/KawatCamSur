"""Database operations for sports events."""

from database import (
    create_sports_event,
    delete_sports_event,
    list_own_sports_events,
    list_published_sports_events,
    list_sports,
    update_sports_event,
)


def fetch_sports():
    return list_sports()


def fetch_published_events():
    return list_published_sports_events()


def fetch_own_events(acting_user_id):
    return list_own_sports_events(acting_user_id)


def create_event(acting_user_id, **values):
    return create_sports_event(
        acting_user_id=acting_user_id,
        **values,
    )


def update_event(event_id, acting_user_id, **values):
    return update_sports_event(
        event_id=event_id,
        acting_user_id=acting_user_id,
        **values,
    )


def delete_event(event_id, acting_user_id):
    return delete_sports_event(
        event_id,
        acting_user_id=acting_user_id,
    )
