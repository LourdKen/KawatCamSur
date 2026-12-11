"""Database operations for user and authentication data."""

from database import (
    authenticate_user,
    get_user,
    get_user_sports,
    register_user,
    save_user_profile,
    set_sport_preference,
)
from database import complete_password_reset as db_complete_password_reset
from database import request_password_reset as db_request_password_reset


def create_user(
    username, email, password, full_name, municipality=None
):
    return register_user(
        username, email, password, full_name, municipality
    )

def authenticate(username_or_email, password):
    return authenticate_user(username_or_email, password)

def find_user(user_id):
    return get_user(user_id)

def update_profile(
    user_id, full_name, municipality, bio, sports,
    skill_level, acting_user_id=None
):
    return save_user_profile(
        user_id, full_name, municipality, bio, sports,
        skill_level, acting_user_id=acting_user_id
    )

def get_user_sport_preferences(user_id):
    return get_user_sports(user_id)

def update_sport_preference(
    user_id, sport_id, skill_level="beginner",
    acting_user_id=None
):
    return set_sport_preference(
        user_id, sport_id, skill_level,
        acting_user_id=acting_user_id
    )

def request_password_reset(email):
    return db_request_password_reset(email)

def complete_password_reset(token, password):
    return db_complete_password_reset(token, password)