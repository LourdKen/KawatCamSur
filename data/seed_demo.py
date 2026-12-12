"""Create or refresh fictional KawatCamSur demo accounts."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from database import (
    _get_audit_hmac_key,
    _hash_password,
    get_connection,
    init_db,
    log_event,
    register_user,
)

DEMO_ACCOUNTS = [
    {
        "username": "demo_admin",
        "email": "demo.admin@kawatcamsur.test",
        "password": "KawatDemo!Admin2026",
        "full_name": "Demo Administrator",
        "role": "admin",
    },
    {
        "username": "demo_user",
        "email": "demo.user@kawatcamsur.test",
        "password": "KawatDemo!User2026",
        "full_name": "Demo Regular User",
        "role": "user",
    },
    {
        "username": "demo_auditor",
        "email": "demo.auditor@kawatcamsur.test",
        "password": "KawatDemo!Audit2026",
        "full_name": "Demo Auditor",
        "role": "auditor",
    },
    {
        "username": "demo_organizer",
        "email": "demo.organizer@kawatcamsur.test",
        "password": "KawatDemo!Sports2026",
        "full_name": "Demo Sports Organizer",
        "role": "sports_organizer",
    },
]


def initialize_demo_accounts():
    """Create missing demo accounts without modifying existing accounts."""
    _get_audit_hmac_key()

    for account in DEMO_ACCOUNTS:
        with get_connection() as conn:
            by_username = conn.execute(
                "SELECT * FROM users WHERE username = ?",
                (account["username"],),
            ).fetchone()

            by_email = conn.execute(
                "SELECT * FROM users WHERE email = ?",
                (account["email"],),
            ).fetchone()

        if by_username or by_email:
            if (
                not by_username
                or not by_email
                or by_username["user_id"] != by_email["user_id"]
                or by_username["role"] != account["role"]
            ):
                raise RuntimeError(
                    "Demo account conflict: " + account["username"]
                )

            print("Already exists:", account["username"])
            continue

        user_id = register_user(
            account["username"],
            account["email"],
            account["password"],
            account["full_name"],
            "Naga City",
        )

        with get_connection() as conn:
            conn.execute(
                "UPDATE users SET role = ? WHERE user_id = ?",
                (account["role"], user_id),
            )

        log_event(
            "demo_account_seeded",
            user_id,
            "user",
            user_id,
            "Demo account role: " + account["role"],
        )

        print("Created:", account["username"])


def seed_demo_accounts():
    """Standalone demo-account setup."""
    init_db(seed_sports=False)
    initialize_demo_accounts()


if __name__ == "__main__":
    seed_demo_accounts()
