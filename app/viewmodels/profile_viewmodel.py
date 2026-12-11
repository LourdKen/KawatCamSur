"""ViewModel for user profile operations."""

from app.repositories import user_repository


class ProfileViewModel:
    """Coordinate profile retrieval and updates."""

    def __init__(self, repository=None):
        self.repository = (
            repository if repository is not None
            else user_repository
        )

    def load_profile(self, user_id, email="", full_name=""):
        """Retrieve profile information and saved sports."""
        profile_data = {
            "name": full_name or "",
            "email": email or "",
            "location": "",
            "skill": "",
            "bio": "",
            "sports": [],
        }

        user = self.repository.find_user(user_id)

        if user:
            profile_data["name"] = user.get("full_name") or ""
            profile_data["email"] = user.get("email") or ""
            profile_data["location"] = user.get("municipality") or ""
            profile_data["bio"] = user.get("bio") or ""

        saved_sports = self.repository.get_user_sport_preferences(
            user_id
        )

        profile_data["sports"] = [
            sport["name"] for sport in saved_sports
        ]

        if saved_sports:
            profile_data["skill"] = (
                saved_sports[0]["skill_level"].capitalize()
            )

        return profile_data, saved_sports

    def save_profile(
        self,
        user_id,
        full_name,
        municipality,
        bio,
        sports,
        skill_level,
        acting_user_id=None,
    ):
        """Save profile data through the repository."""
        return self.repository.update_profile(
            user_id=user_id,
            full_name=full_name,
            municipality=municipality,
            bio=bio,
            sports=sports,
            skill_level=skill_level,
            acting_user_id=acting_user_id,
        )
