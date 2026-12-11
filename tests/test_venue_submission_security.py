import pytest

import database


@pytest.fixture
def venue_test_data(tmp_path, monkeypatch):
    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test_venue_submission.db",
    )

    database.init_db()

    user_id = database.register_user(
        "venueuser",
        "venueuser@example.com",
        "password123",
        "Venue User",
    )

    organizer_id = database.register_user(
        "venueorganizer",
        "venueorganizer@example.com",
        "password123",
        "Venue Organizer",
    )

    with database.get_connection() as conn:
        conn.execute(
            "UPDATE users SET role = 'sports_organizer' WHERE user_id = ?",
            (organizer_id,),
        )

    sports = database.list_sports()
    assert sports, "Test database must contain at least one sport."

    return {
        "user_id": user_id,
        "organizer_id": organizer_id,
        "sport_id": sports[0]["sport_id"],
    }


def submit_test_venue(user_id, sport_id, **overrides):
    data = {
        "name": "Test Sports Venue",
        "added_by": user_id,
        "sport_ids": [sport_id],
        "address": "Test Street",
        "municipality": "Naga City",
        "latitude": 13.6218,
        "longitude": 123.1948,
        "description": "Venue submission security test.",
    }
    data.update(overrides)
    return database.add_venue(**data)


def test_user_can_submit_venue_as_approved(venue_test_data):
    venue_id = submit_test_venue(
        venue_test_data["user_id"],
        venue_test_data["sport_id"],
    )

    with database.get_connection() as conn:
        venue = conn.execute(
            "SELECT status, added_by FROM venues WHERE venue_id = ?",
            (venue_id,),
        ).fetchone()

        sport = conn.execute(
            """
            SELECT sport_id FROM venue_sports
            WHERE venue_id = ?
            """,
            (venue_id,),
        ).fetchone()

    assert venue is not None
    assert venue["status"] == "approved"
    assert venue["added_by"] == venue_test_data["user_id"]
    assert sport["sport_id"] == venue_test_data["sport_id"]


def test_sports_organizer_cannot_submit_venue(venue_test_data):
    with pytest.raises(PermissionError):
        submit_test_venue(
            venue_test_data["organizer_id"],
            venue_test_data["sport_id"],
        )


def test_inactive_user_cannot_submit_venue(venue_test_data):
    with database.get_connection() as conn:
        conn.execute(
            "UPDATE users SET is_active = 0 WHERE user_id = ?",
            (venue_test_data["user_id"],),
        )

    with pytest.raises(PermissionError):
        submit_test_venue(
            venue_test_data["user_id"],
            venue_test_data["sport_id"],
        )


def test_user_without_database_permission_cannot_submit_venue(
    venue_test_data,
):
    with database.get_connection() as conn:
        conn.execute("""
            DELETE FROM role_permissions
            WHERE role_id = (
                SELECT role_id FROM roles WHERE role_name = 'user'
            )
            AND permission_id = (
                SELECT permission_id
                FROM permissions
                WHERE permission_name = 'submit_venue'
            )
        """)

    with pytest.raises(PermissionError):
        submit_test_venue(
            venue_test_data["user_id"],
            venue_test_data["sport_id"],
        )


@pytest.mark.parametrize(
    "overrides",
    [
        {"name": "   "},
        {"sport_ids": []},
        {"sport_ids": [999999]},
        {"latitude": 91},
        {"longitude": 181},
        {"latitude": float("nan")},
        {"latitude": None},
    ],
)
def test_invalid_venue_data_is_rejected(venue_test_data, overrides):
    with pytest.raises(ValueError):
        submit_test_venue(
            venue_test_data["user_id"],
            venue_test_data["sport_id"],
            **overrides,
        )

