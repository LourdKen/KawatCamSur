"""Tests for the profile ViewModel."""

from app.viewmodels.profile_viewmodel import ProfileViewModel


class FakeUserRepository:
    def __init__(self):
        self.saved_profile = None

    def find_user(self, user_id):
        return {
            "full_name": "Test User",
            "email": "test@example.com",
            "municipality": "Naga City",
            "bio": "Test bio",
        }

    def get_user_sport_preferences(self, user_id):
        return [
            {"name": "Basketball", "skill_level": "intermediate"},
            {"name": "Volleyball", "skill_level": "beginner"},
        ]

    def update_profile(self, **kwargs):
        self.saved_profile = kwargs
        return True


def test_load_profile_returns_user_and_sports():
    repository = FakeUserRepository()
    viewmodel = ProfileViewModel(repository=repository)

    profile, saved_sports = viewmodel.load_profile(1)

    assert profile["name"] == "Test User"
    assert profile["email"] == "test@example.com"
    assert profile["location"] == "Naga City"
    assert profile["bio"] == "Test bio"
    assert profile["sports"] == ["Basketball", "Volleyball"]
    assert profile["skill"] == "Intermediate"
    assert len(saved_sports) == 2


def test_load_profile_uses_fallback_values():
    class EmptyRepository(FakeUserRepository):
        def find_user(self, user_id):
            return None

        def get_user_sport_preferences(self, user_id):
            return []

    viewmodel = ProfileViewModel(repository=EmptyRepository())

    profile, saved_sports = viewmodel.load_profile(
        1,
        email="fallback@example.com",
        full_name="Fallback User",
    )

    assert profile["name"] == "Fallback User"
    assert profile["email"] == "fallback@example.com"
    assert profile["sports"] == []
    assert profile["skill"] == ""
    assert saved_sports == []


def test_save_profile_passes_acting_user_id():
    repository = FakeUserRepository()
    viewmodel = ProfileViewModel(repository=repository)

    result = viewmodel.save_profile(
        user_id=1,
        full_name="Updated User",
        municipality="Naga City",
        bio="Updated bio",
        sports=["Basketball"],
        skill_level="Advanced",
        acting_user_id=2,
    )

    assert result is True
    assert repository.saved_profile["user_id"] == 1
    assert repository.saved_profile["acting_user_id"] == 2
    assert repository.saved_profile["sports"] == ["Basketball"]
