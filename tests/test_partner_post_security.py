
import pytest

import database


@pytest.fixture
def partner_users(tmp_path, monkeypatch):
    """Create an isolated database with two users."""

    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test_partner_posts.db"
    )

    database.init_db()

    owner_id = database.register_user(
        "postowner",
        "owner@example.com",
        "password123",
        "Post Owner"
    )

    other_user_id = database.register_user(
        "otheruser",
        "other@example.com",
        "password123",
        "Other User"
    )

    sport_id = database.get_or_create_sport("Basketball")

    return {
        "owner_id": owner_id,
        "other_user_id": other_user_id,
        "sport_id": sport_id,
    }

def test_user_cannot_create_post_as_another_user(partner_users):
    with pytest.raises(PermissionError):
        database.create_partner_post(
            requester_id=partner_users["owner_id"],
            sport_id=partner_users["sport_id"],
            scheduled_at="2026-12-20 10:00",
            acting_user_id=partner_users["other_user_id"],
        )

def test_user_cannot_join_using_another_user_id(partner_users):
    with pytest.raises(PermissionError):
        database.join_partner_post(
            post_id=1,
            user_id=partner_users["owner_id"],
            acting_user_id=partner_users["other_user_id"],
        )

def test_user_cannot_respond_as_another_owner(partner_users):
    with pytest.raises(PermissionError):
        database.respond_to_join(
            response_id=1,
            accept=True,
            owner_id=partner_users["owner_id"],
            acting_user_id=partner_users["other_user_id"],
        )

def test_join_requires_authenticated_user(partner_users):
    with pytest.raises(PermissionError):
        database.join_partner_post(
            post_id=1,
            user_id=partner_users["other_user_id"],
        )

def test_respond_requires_authenticated_user(partner_users):
    with pytest.raises(PermissionError):
        database.respond_to_join(
            response_id=1,
            accept=True,
            owner_id=partner_users["owner_id"],
        )


def test_user_can_create_own_partner_post(partner_users):
    post_id = database.create_partner_post(
        requester_id=partner_users["owner_id"],
        sport_id=partner_users["sport_id"],
        scheduled_at="2026-12-20 10:00",
        slots_needed=2,
        acting_user_id=partner_users["owner_id"],
    )

    with database.get_connection() as conn:
        post = conn.execute(
            "SELECT requester_id FROM partner_posts WHERE post_id = ?",
            (post_id,),
        ).fetchone()

    assert post is not None
    assert post["requester_id"] == partner_users["owner_id"]


def test_user_can_join_partner_post(partner_users):
    post_id = database.create_partner_post(
        requester_id=partner_users["owner_id"],
        sport_id=partner_users["sport_id"],
        scheduled_at="2026-12-20 10:00",
        acting_user_id=partner_users["owner_id"],
    )

    database.join_partner_post(
        post_id=post_id,
        user_id=partner_users["other_user_id"],
        acting_user_id=partner_users["other_user_id"],
    )

    with database.get_connection() as conn:
        response = conn.execute(
            "SELECT user_id FROM partner_responses WHERE post_id = ?",
            (post_id,),
        ).fetchone()

    assert response is not None
    assert response["user_id"] == partner_users["other_user_id"]


def test_post_owner_can_accept_join_request(partner_users):
    post_id = database.create_partner_post(
        requester_id=partner_users["owner_id"],
        sport_id=partner_users["sport_id"],
        scheduled_at="2026-12-20 10:00",
        slots_needed=2,
        acting_user_id=partner_users["owner_id"],
    )

    database.join_partner_post(
        post_id=post_id,
        user_id=partner_users["other_user_id"],
        acting_user_id=partner_users["other_user_id"],
    )

    with database.get_connection() as conn:
        response = conn.execute(
            "SELECT response_id FROM partner_responses WHERE post_id = ?",
            (post_id,),
        ).fetchone()

    database.respond_to_join(
        response_id=response["response_id"],
        accept=True,
        owner_id=partner_users["owner_id"],
        acting_user_id=partner_users["owner_id"],
    )

    with database.get_connection() as conn:
        updated = conn.execute(
            "SELECT status FROM partner_responses WHERE response_id = ?",
            (response["response_id"],),
        ).fetchone()

    assert updated["status"] == "accepted"
