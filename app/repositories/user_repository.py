
"""Database operations for user profile data."""

from database import (
    register_user,
    authenticate_user,
    get_user,
    save_user_profile,
    get_user_sports,
    set_sport_preference,
)

def create_user(username, email, password, full_name, municipality=None):
    """Create a new user account."""
    return register_user(
        username,
        email,
        password,
        full_name,
        municipality,
    )

def authenticate(username_or_email, password):
    """Authenticate a user and return their account information."""
    return authenticate_user(username_or_email, password)

def find_user(user_id):
    """Retrieve a user by ID."""
    return get_user(user_id)

def update_profile(
    user_id,
    full_name,
    municipality,
    bio,
    sports,
    skill_level,
    acting_user_id=None,
):
    return save_user_profile(
        user_id,
        full_name,
        municipality,
        bio,
        sports,
        skill_level,
        acting_user_id=acting_user_id,
    )
def get_user_sport_preferences(user_id):
    """Retrieve a user's selected sports."""
    return get_user_sports(user_id)

def update_sport_preference(
    user_id,
    sport_id,
    skill_level="beginner",
    acting_user_id=None,
):
    """Update a user's sport preference with ownership verification."""
    return set_sport_preference(
        user_id,
        sport_id,
        skill_level,
        acting_user_id=acting_user_id,
    )