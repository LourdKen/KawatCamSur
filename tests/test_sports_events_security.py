import pytest

import database


@pytest.fixture
def event_test_users(tmp_path, monkeypatch):
    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test_sports_events.db",
    )

    database.init_db()

    user_id = database.register_user(
        "normaluser",
        "user@example.com",
        "password123",
        "Normal User",
    )
    admin_id = database.register_user(
        "adminuser",
        "admin@example.com",
        "password123",
        "Admin User",
    )
    organizer_id = database.register_user(
        "organizer",
        "organizer@example.com",
        "password123",
        "Sports Organizer",
    )
    second_organizer_id = database.register_user(
        "organizer2",
        "organizer2@example.com",
        "password123",
        "Second Organizer",
    )

    with database.get_connection() as conn:
        conn.execute(
            "UPDATE users SET role = 'admin' WHERE user_id = ?",
            (admin_id,),
        )
        conn.execute(
            "UPDATE users SET role = 'sports_organizer' WHERE user_id = ?",
            (organizer_id,),
        )
        conn.execute(
            "UPDATE users SET role = 'sports_organizer' WHERE user_id = ?",
            (second_organizer_id,),
        )

    sports = database.list_sports()
    assert sports, "Test database must contain at least one sport."

    return {
        "user_id": user_id,
        "admin_id": admin_id,
        "organizer_id": organizer_id,
        "second_organizer_id": second_organizer_id,
        "sport_id": sports[0]["sport_id"],
    }


def create_test_event(user_id, sport_id, title="Test Basketball Tournament"):
    return database.create_sports_event(
        acting_user_id=user_id,
        title=title,
        sport_id=sport_id,
        event_type="tournament",
        location="Test Sports Complex",
        event_date="2026-12-20",
        start_time="09:00",
        end_time="17:00",
        description="Automated sports event test.",
    )


def test_sports_organizer_can_create_event(event_test_users):
    event_id = create_test_event(
        event_test_users["organizer_id"],
        event_test_users["sport_id"],
    )

    assert isinstance(event_id, int)
    assert event_id > 0

    events = database.list_own_sports_events(
        event_test_users["organizer_id"]
    )
    assert any(event["event_id"] == event_id for event in events)


def test_regular_user_cannot_create_event(event_test_users):
    with pytest.raises(PermissionError):
        create_test_event(
            event_test_users["user_id"],
            event_test_users["sport_id"],
        )


def test_organizer_cannot_update_another_organizers_event(event_test_users):
    event_id = create_test_event(
        event_test_users["organizer_id"],
        event_test_users["sport_id"],
    )

    with pytest.raises(PermissionError):
        database.update_sports_event(
            event_id=event_id,
            acting_user_id=event_test_users["second_organizer_id"],
            title="Unauthorized Update",
            sport_id=event_test_users["sport_id"],
            event_type="match",
            location="Another Location",
            event_date="2026-12-21",
            start_time="10:00",
        )


def test_organizer_cannot_delete_another_organizers_event(event_test_users):
    event_id = create_test_event(
        event_test_users["organizer_id"],
        event_test_users["sport_id"],
    )

    with pytest.raises(PermissionError):
        database.delete_sports_event(
            event_id,
            event_test_users["second_organizer_id"],
        )

    events = database.list_own_sports_events(
        event_test_users["organizer_id"]
    )
    assert any(event["event_id"] == event_id for event in events)


def test_admin_can_manage_another_organizers_event(event_test_users):
    event_id = create_test_event(
        event_test_users["organizer_id"],
        event_test_users["sport_id"],
    )

    result = database.update_sports_event(
        event_id=event_id,
        acting_user_id=event_test_users["admin_id"],
        title="Admin Updated Tournament",
        sport_id=event_test_users["sport_id"],
        event_type="tournament",
        location="Updated Sports Complex",
        event_date="2026-12-22",
        start_time="08:00",
    )

    assert result is True

    events = database.list_own_sports_events(
        event_test_users["admin_id"]
    )
    assert any(
        event["event_id"] == event_id
        and event["title"] == "Admin Updated Tournament"
        for event in events
    )


def test_cancelled_event_is_hidden_from_published_list(event_test_users):
    event_id = create_test_event(
        event_test_users["organizer_id"],
        event_test_users["sport_id"],
    )

    database.update_sports_event(
        event_id=event_id,
        acting_user_id=event_test_users["organizer_id"],
        title="Cancelled Tournament",
        sport_id=event_test_users["sport_id"],
        event_type="tournament",
        location="Test Sports Complex",
        event_date="2026-12-20",
        start_time="09:00",
        status="cancelled",
    )

    published = database.list_published_sports_events()

    assert not any(event["event_id"] == event_id for event in published)

    managed = database.list_own_sports_events(
        event_test_users["organizer_id"]
    )
    assert any(
        event["event_id"] == event_id
        and event["status"] == "cancelled"
        for event in managed
    )


def test_inactive_organizer_cannot_create_event(event_test_users):
    organizer_id = event_test_users["organizer_id"]

    with database.get_connection() as conn:
        conn.execute(
            "UPDATE users SET is_active = 0 WHERE user_id = ?",
            (organizer_id,),
        )

    with pytest.raises(PermissionError):
        create_test_event(
            organizer_id,
            event_test_users["sport_id"],
        )

def test_sports_event_operations_require_database_permissions(event_test_users):
    organizer_id = event_test_users["organizer_id"]
    sport_id = event_test_users["sport_id"]

    with database.get_connection() as conn:
        conn.execute("""
            DELETE FROM role_permissions
            WHERE role_id = (
                SELECT role_id FROM roles
                WHERE role_name = 'sports_organizer'
            )
            AND permission_id = (
                SELECT permission_id FROM permissions
                WHERE permission_name = 'create_sports_events'
            )
        """)

    with pytest.raises(PermissionError):
        create_test_event(organizer_id, sport_id)

    with database.get_connection() as conn:
        conn.execute("""
            DELETE FROM role_permissions
            WHERE role_id = (
                SELECT role_id FROM roles
                WHERE role_name = 'sports_organizer'
            )
            AND permission_id = (
                SELECT permission_id FROM permissions
                WHERE permission_name = 'manage_own_sports_events'
            )
        """)

    with pytest.raises(PermissionError):
        database.list_own_sports_events(organizer_id)


@pytest.mark.parametrize("event_date", [
    "2026-02-30",
    "20-12-2026",
    "",
])
def test_create_event_rejects_invalid_dates(event_test_users, event_date):
    with pytest.raises(ValueError):
        database.create_sports_event(
            acting_user_id=event_test_users["organizer_id"],
            title="Invalid Date Event",
            sport_id=event_test_users["sport_id"],
            event_type="tournament",
            location="Test Sports Complex",
            event_date=event_date,
            start_time="09:00",
        )


@pytest.mark.parametrize("start_time", [
    "25:00",
    "9:00 AM",
    "",
])
def test_create_event_rejects_invalid_start_times(
    event_test_users, start_time
):
    with pytest.raises(ValueError):
        database.create_sports_event(
            acting_user_id=event_test_users["organizer_id"],
            title="Invalid Time Event",
            sport_id=event_test_users["sport_id"],
            event_type="tournament",
            location="Test Sports Complex",
            event_date="2026-12-20",
            start_time=start_time,
        )


@pytest.mark.parametrize("end_time", ["09:00", "08:59", "25:00"])
def test_create_event_rejects_invalid_end_times(
    event_test_users, end_time
):
    with pytest.raises(ValueError):
        database.create_sports_event(
            acting_user_id=event_test_users["organizer_id"],
            title="Invalid End Time Event",
            sport_id=event_test_users["sport_id"],
            event_type="tournament",
            location="Test Sports Complex",
            event_date="2026-12-20",
            start_time="09:00",
            end_time=end_time,
        )
