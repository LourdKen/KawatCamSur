"""Tests for the sports events ViewModel."""

from app.viewmodels.sports_events_viewmodel import SportsEventsViewModel


class FakeSportsRepository:
    def fetch_sports(self):
        return [{"sport_id": 1, "name": "Basketball"}]

    def fetch_published_events(self):
        return [{"event_id": 1, "title": "School Tournament"}]

    def fetch_own_events(self, acting_user_id):
        return [{"event_id": 2, "organizer_id": acting_user_id}]

    def create_event(self, acting_user_id, **values):
        return {"acting_user_id": acting_user_id, **values}

    def update_event(self, event_id, acting_user_id, **values):
        return {
            "event_id": event_id,
            "acting_user_id": acting_user_id,
            **values,
        }

    def delete_event(self, event_id, acting_user_id):
        return event_id, acting_user_id


def test_get_sports():
    viewmodel = SportsEventsViewModel(FakeSportsRepository())
    assert viewmodel.get_sports()[0]["name"] == "Basketball"


def test_get_published_events():
    viewmodel = SportsEventsViewModel(FakeSportsRepository())
    assert viewmodel.get_published_events()[0]["event_id"] == 1


def test_get_own_events():
    viewmodel = SportsEventsViewModel(FakeSportsRepository())
    assert viewmodel.get_own_events(10)[0]["organizer_id"] == 10


def test_create_event():
    viewmodel = SportsEventsViewModel(FakeSportsRepository())
    result = viewmodel.create_event(10, title="Tournament")
    assert result == {"acting_user_id": 10, "title": "Tournament"}


def test_update_event():
    viewmodel = SportsEventsViewModel(FakeSportsRepository())
    result = viewmodel.update_event(5, 10, title="Updated")
    assert result["event_id"] == 5
    assert result["acting_user_id"] == 10


def test_delete_event():
    viewmodel = SportsEventsViewModel(FakeSportsRepository())
    assert viewmodel.delete_event(5, 10) == (5, 10)
