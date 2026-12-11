"""Database operations for partner finder and connection requests."""

from database import (
    create_connection_request,
    get_connection,
    list_partner_profiles,
    respond_to_connection_request,
)


def fetch_partner_profiles(current_user_id=None):
    return list_partner_profiles(current_user_id)


def fetch_relationship_requests(current_user_id, player_id):
    conn = get_connection()

    try:
        rows = conn.execute(
            """
            SELECT request_id, sender_id, receiver_id, status
            FROM connection_requests
            WHERE (
                sender_id = ? AND receiver_id = ?
            )
            OR (
                sender_id = ? AND receiver_id = ?
            )
            ORDER BY request_id DESC
            """,
            (
                current_user_id,
                player_id,
                player_id,
                current_user_id,
            ),
        ).fetchall()

        return [dict(row) for row in rows]
    finally:
        conn.close()


def send_connection_request(sender_id, receiver_id):
    return create_connection_request(sender_id, receiver_id)


def respond_to_request(receiver_id, request_id, decision):
    return respond_to_connection_request(
        authenticated_receiver_id=receiver_id,
        request_id=request_id,
        decision=decision,
    )
