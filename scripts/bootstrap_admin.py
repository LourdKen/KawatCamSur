
import sys
from pathlib import Path

# Allow importing database.py from the project root
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from database import DB_PATH, get_connection, init_db


def main():
    print("=== KawatCamSur Admin Bootstrap ===")
    print(f"Database: {DB_PATH}")

    init_db(seed_sports=False)

    email = input("\nEnter the registered account's email: ").strip()

    if not email:
        print("Email cannot be empty.")
        return

    with get_connection() as conn:
        user = conn.execute(
            """
            SELECT user_id, username, email, full_name, role
            FROM users
            WHERE LOWER(email) = LOWER(?)
            """,
            (email,),
        ).fetchone()

        if user is None:
            print("Account not found. Register the account first.")
            return

        print("\nAccount found:")
        print(f"Name:     {user['full_name']}")
        print(f"Username: {user['username']}")
        print(f"Email:    {user['email']}")
        print(f"Role:     {user['role']}")

        if user["role"] == "admin":
            print("\nThis account is already an admin.")
            return

        confirmation = input(
            "\nType PROMOTE to grant this account admin access: "
        ).strip()

        if confirmation != "PROMOTE":
            print("Promotion cancelled.")
            return

        conn.execute(
            "UPDATE users SET role = 'admin' WHERE user_id = ?",
            (user["user_id"],),
        )

    print("\nAdmin promotion successful.")
    print("Log out and log in again for the new role to take effect.")


if __name__ == "__main__":
    main()
