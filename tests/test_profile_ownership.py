
import pytest

import database


@pytest.fixture
def profile_users(tmp_path, monkeypatch):
    """Create isolated user accounts for profile ownership tests."""

    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test_profiles.db"
    )

    database.init_db()

    user1_id = database.register_user(
        "userone",
        "userone@example.com",
        "password123",
        "User One"
    )

    user2_id = database.register_user(
        "usertwo",
        "usertwo@example.com",
        "password123",
        "User Two"
    )

    return {
        "user1_id": user1_id,
        "user2_id": user2_id,
    }


def test_user_cannot_update_another_users_profile(profile_users):
    with pytest.raises(PermissionError):
        database.save_user_profile(
            user_id=profile_users["user2_id"],
            full_name="Changed Name",
            municipality="Naga",
            bio="Unauthorized update",
            sports=[],
            skill_level="beginner",
            acting_user_id=profile_users["user1_id"],
        )


def test_user_cannot_update_profile_without_actor_id(profile_users):
    with pytest.raises(PermissionError):
        database.save_user_profile(
            user_id=profile_users["user1_id"],
            full_name="Changed Name",
            municipality="Naga",
            bio="Missing actor",
            sports=[],
            skill_level="beginner",
        )


def test_user_can_update_own_profile(profile_users):
    result = database.save_user_profile(
        user_id=profile_users["user1_id"],
        full_name="Updated User",
        municipality="Naga",
        bio="My updated profile",
        sports=[],
        skill_level="beginner",
        acting_user_id=profile_users["user1_id"],
    )

    assert result is True

    user = database.get_user(profile_users["user1_id"])

    assert user["full_name"] == "Updated User"
    assert user["municipality"] == "Naga"
    assert user["bio"] == "My updated profile"
