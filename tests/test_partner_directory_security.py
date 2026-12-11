
import pytest

import database


@pytest.fixture
def directory_users(tmp_path, monkeypatch):
    """Create an isolated database for partner-directory tests."""

    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test_directory.db"
    )

    database.init_db()

    user1_id = database.register_user(
        "directoryuser1",
        "directory1@example.com",
        "password123",
        "Directory User One"
    )

    user2_id = database.register_user(
        "directoryuser2",
        "directory2@example.com",
        "password123",
        "Directory User Two"
    )

    return {
        "user1_id": user1_id,
        "user2_id": user2_id,
    }


def test_directory_requires_authenticated_user():
    with pytest.raises(PermissionError):
        database.list_partner_profiles()


def test_directory_rejects_nonexistent_user(directory_users):
    with pytest.raises(PermissionError):
        database.list_partner_profiles(999999)


def test_authenticated_user_can_view_partner_directory(directory_users):
    profiles = database.list_partner_profiles(
        directory_users["user1_id"]
    )

    profile_ids = {profile["user_id"] for profile in profiles}

    assert directory_users["user1_id"] in profile_ids
    assert directory_users["user2_id"] in profile_ids
