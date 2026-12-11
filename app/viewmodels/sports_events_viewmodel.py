"""ViewModel for sports event operations."""

from app.repositories import sports_events_repository


class SportsEventsViewModel:
    """Coordinate sports event retrieval and management."""

    def __init__(self, repository=None):
        self.repository = (
            repository
            if repository is not None
            else sports_events_repository
        )

    def get_sports(self):
        return self.repository.fetch_sports()

    def get_published_events(self):
        return self.repository.fetch_published_events()

    def get_own_events(self, acting_user_id):
        return self.repository.fetch_own_events(acting_user_id)

    def create_event(self, acting_user_id, **values):
        return self.repository.create_event(
            acting_user_id,
            **values,
        )

    def update_event(self, event_id, acting_user_id, **values):
        return self.repository.update_event(
            event_id,
            acting_user_id,
            **values,
        )

    def delete_event(self, event_id, acting_user_id):
        return self.repository.delete_event(
            event_id,
            acting_user_id,
        )
