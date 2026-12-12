import pytest

from app.repositories import admin_repository as admin
from app.repositories import auditor_repository as auditor
from app.repositories import dashboard_repository as dashboard
from app.repositories import partner_finder_repository as partner
from app.repositories import sports_events_repository as events
from app.repositories import user_repository as users
from app.repositories import venue_repository as venues

CASES = [
    (admin, "fetch_users", "list_users", (10,), {}, (10,), {}),
    (admin, "fetch_audit_records", "get_audit_records", (10,), {"limit": 20, "account_id": 5}, (10,), {"limit": 20, "account_id": 5}),
    (admin, "fetch_password_reset_requests", "list_password_reset_requests", (10,), {}, (10,), {}),
    (admin, "approve_reset", "approve_password_reset", (3, 10), {}, (3, 10), {}),
    (admin, "reject_reset", "reject_password_reset", (3, 10), {}, (3, 10), {}),
    (admin, "update_user_status", "set_user_active", (5, False, 10), {}, (5, False, 10), {}),
    (admin, "update_user_role", "set_user_role", (5, "auditor", 10), {}, (5, "auditor", 10), {}),
    (admin, "fetch_venues", "list_venues", ("pending", 10), {}, (), {"status": "pending", "admin_id": 10}),
    (admin, "remove_venue", "delete_venue", (7, 10), {}, (7, 10), {}),

    (auditor, "fetch_audit_records", "get_audit_records_for_auditor", (20,), {"limit": 15}, (20,), {"limit": 15}),
    (auditor, "fetch_users", "list_users_for_auditor", (20,), {}, (20,), {}),

    (dashboard, "fetch_dashboard_data", "get_dashboard_data", (), {}, (), {}),

    (users, "create_user", "register_user", ("player", "player@example.test", "Password123!", "Test Player"), {"municipality": "Naga"}, ("player", "player@example.test", "Password123!", "Test Player", "Naga"), {}),
    (users, "authenticate", "authenticate_user", ("player", "Password123!"), {}, ("player", "Password123!"), {}),
    (users, "find_user", "get_user", (5,), {}, (5,), {}),
    (users, "update_profile", "save_user_profile", (5, "Player", "Naga", "Bio", ["Basketball"], "beginner"), {"acting_user_id": 8}, (5, "Player", "Naga", "Bio", ["Basketball"], "beginner"), {"acting_user_id": 8}),
    (users, "get_user_sport_preferences", "get_user_sports", (5,), {}, (5,), {}),
    (users, "update_sport_preference", "set_sport_preference", (5, 2), {"skill_level": "advanced", "acting_user_id": 8}, (5, 2, "advanced"), {"acting_user_id": 8}),
    (users, "request_password_reset", "db_request_password_reset", ("player@example.test",), {}, ("player@example.test",), {}),
    (users, "complete_password_reset", "db_complete_password_reset", ("token123", "NewPassword123!"), {}, ("token123", "NewPassword123!"), {}),

    (partner, "fetch_partner_profiles", "list_partner_profiles", (5,), {}, (5,), {}),
    (partner, "send_connection_request", "create_connection_request", (5, 8), {}, (5, 8), {}),
    (partner, "respond_to_request", "respond_to_connection_request", (8, 12, "accepted"), {}, (), {"authenticated_receiver_id": 8, "request_id": 12, "decision": "accepted"}),

    (events, "fetch_sports", "list_sports", (), {}, (), {}),
    (events, "fetch_published_events", "list_published_sports_events", (), {}, (), {}),
    (events, "fetch_own_events", "list_own_sports_events", (8,), {}, (8,), {}),
    (events, "create_event", "create_sports_event", (8,), {"name": "Test Event"}, (), {"acting_user_id": 8, "name": "Test Event"}),
    (events, "update_event", "update_sports_event", (3, 8), {"name": "Updated Event"}, (), {"event_id": 3, "acting_user_id": 8, "name": "Updated Event"}),
    (events, "delete_event", "delete_sports_event", (3, 8), {}, (3,), {"acting_user_id": 8}),

    (venues, "create_sport", "get_or_create_sport", ("Basketball",), {}, ("Basketball",), {}),
    (venues, "submit_venue", "add_venue", ("Test Court", 8, [1]), {"municipality": "Naga"}, (), {"name": "Test Court", "added_by": 8, "sport_ids": [1], "address": None, "municipality": "Naga", "latitude": None, "longitude": None, "venue_type": None, "description": None}),
    (venues, "get_approved_venues", "list_venues", (), {"sport_id": 1, "municipality": "Naga"}, (), {"sport_id": 1, "municipality": "Naga", "status": "approved"}),
    (venues, "update_venue_status", "set_venue_status", (3, "approved", 10), {}, (3, "approved", 10), {}),
    (venues, "get_pending_venues", "list_pending_venues", (10,), {}, (10,), {}),
    (venues, "get_pending_venue_edits", "list_pending_venue_edits", (10,), {}, (10,), {}),
    (venues, "approve_edit", "approve_venue_edit", (4, 10), {}, (4, 10), {}),
    (venues, "reject_edit", "reject_venue_edit", (4, 10), {}, (4, 10), {}),
]


@pytest.mark.parametrize(
    "module,wrapper,dependency,args,kwargs,expected_args,expected_kwargs",
    CASES,
    ids=[f"{case[0].__name__}.{case[1]}" for case in CASES],
)
def test_repository_delegates_to_database(
    monkeypatch, module, wrapper, dependency,
    args, kwargs, expected_args, expected_kwargs,
):
    calls = []
    expected_result = object()

    def fake_database_function(*call_args, **call_kwargs):
        calls.append((call_args, call_kwargs))
        return expected_result

    monkeypatch.setattr(module, dependency, fake_database_function)

    result = getattr(module, wrapper)(*args, **kwargs)

    assert result is expected_result
    assert calls == [(expected_args, expected_kwargs)]


def test_fetch_relationship_requests_returns_rows_and_closes_connection(
    monkeypatch,
):
    rows = [
        {
            "request_id": 12,
            "sender_id": 5,
            "receiver_id": 8,
            "status": "pending",
        }
    ]

    class FakeConnection:
        closed = False
        query = None
        parameters = None

        def execute(self, query, parameters):
            self.query = query
            self.parameters = parameters
            return self

        def fetchall(self):
            return rows

        def close(self):
            self.closed = True

    connection = FakeConnection()
    monkeypatch.setattr(partner, "get_connection", lambda: connection)

    result = partner.fetch_relationship_requests(5, 8)

    assert result == rows
    assert connection.parameters == (5, 8, 8, 5)
    assert "connection_requests" in connection.query
    assert connection.closed is True
