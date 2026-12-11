
import pytest

import database


@pytest.fixture
def inactive_player_users(tmp_path, monkeypatch):
    """Create an isolated database with a regular user and an admin."""

    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test_inactive_players.db",
    )

    database.init_db()

    user_id = database.register_user(
        "inactiveuser",
        "inactive@example.com",
        "password123",
        "Inactive User",
    )

    admin_id = database.register_user(
        "inactiveadmin",
        "admin@example.com",
        "password123",
        "Inactive Admin",
    )

    with database.get_connection() as conn:
        conn.execute(
            "UPDATE users SET role = 'admin' WHERE user_id = ?",
            (admin_id,),
        )

    return {
        "user_id": user_id,
        "admin_id": admin_id,
    }


def test_inactive_players_requires_admin(inactive_player_users):
    with pytest.raises(PermissionError):
        database.list_inactive_players()


def test_regular_user_cannot_view_inactive_players(inactive_player_users):
    with pytest.raises(PermissionError):
        database.list_inactive_players(
            admin_id=inactive_player_users["user_id"]
        )


def test_admin_can_view_inactive_players(inactive_player_users):
    result = database.list_inactive_players(
        admin_id=inactive_player_users["admin_id"]
    )

    assert isinstance(result, list)


def test_invalid_days_value_is_rejected(inactive_player_users):
    with pytest.raises(ValueError):
        database.list_inactive_players(
            days=-1,
            admin_id=inactive_player_users["admin_id"],
        )
