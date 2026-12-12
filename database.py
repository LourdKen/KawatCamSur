
"""
KawatCamSur - database helper module (SQLite).

Usage:
    from database import init_db
    init_db()
"""

import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path

import bcrypt
from dotenv import load_dotenv

from app.crypto import decrypt_data, encrypt_data

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

APP_DATA_DIR = Path(
    os.getenv("FLET_APP_STORAGE_DATA") or Path.cwd()
)

DB_PATH = APP_DATA_DIR / "kawatcamsur.db"

SCHEMA_CANDIDATES = [
    BASE_DIR / "data" / "schema.sql",
    BASE_DIR / "schema.sql",
]

DEFAULT_SPORTS = [
    "Basketball", "Volleyball", "Badminton", "Football",
    "Table Tennis", "Tennis", "Swimming", "Running",
    "Cycling", "Futsal",
]

PBKDF2_ITERATIONS = 200_000
INACTIVE_DAYS = 60
MAX_FAILED_LOGIN_ATTEMPTS = 3
LOGIN_LOCKOUT_SECONDS = 300


def _get_audit_hmac_key():
    """Load and validate the dedicated audit integrity key."""

    value = os.getenv("AUDIT_HMAC_KEY")

    if not value:
        raise RuntimeError("AUDIT_HMAC_KEY is not configured.")

    try:
        key = bytes.fromhex(value)
    except ValueError as exc:
        raise RuntimeError(
            "AUDIT_HMAC_KEY must be a 64-character hexadecimal value."
        ) from exc

    if len(key) != 32:
        raise RuntimeError(
            "AUDIT_HMAC_KEY must contain exactly 32 bytes."
        )

    return key


def _audit_event_signature(event):
    """Create an HMAC-SHA256 signature for an audit event."""

    payload = json.dumps(
        [
            event["event_id"],
            event["user_id"],
            event["action"],
            event["entity_type"],
            event["entity_id"],
            event["details"],
            event["created_at"],
        ],
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")

    return hmac.new(
        _get_audit_hmac_key(),
        payload,
        hashlib.sha256,
    ).hexdigest()


def _insert_audit_event(
    conn,
    user_id,
    action,
    entity_type=None,
    entity_id=None,
    details=None,
):
    """Insert and sign an audit event using the caller's transaction."""

    cursor = conn.execute(
        """
        INSERT INTO audit_events (
            user_id, action, entity_type, entity_id, details
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (user_id, action, entity_type, entity_id, details),
    )

    event = conn.execute(
        """
        SELECT event_id, user_id, action, entity_type,
               entity_id, details, created_at
        FROM audit_events
        WHERE event_id = ?
        """,
        (cursor.lastrowid,),
    ).fetchone()

    signature = _audit_event_signature(event)

    conn.execute(
        "UPDATE audit_events SET integrity_hash = ? WHERE event_id = ?",
        (signature, cursor.lastrowid),
    )

    return cursor.lastrowid


def verify_audit_event(event):
    """Return the integrity status of one audit event."""

    stored_hash = event["integrity_hash"]

    if not stored_hash:
        return "legacy_unverified"

    expected_hash = _audit_event_signature(event)

    return (
        "verified"
        if hmac.compare_digest(stored_hash, expected_hash)
        else "tampered"
    )


def _add_audit_integrity_status(records):
    """Add an integrity status to each returned audit record."""

    for record in records:
        record["integrity_status"] = verify_audit_event(record)

    return records


# =====================================================
# CONNECTION AND DATABASE SETUP
# =====================================================

def get_connection() -> sqlite3.Connection:
    """Open a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def get_geocoding_cache(query_key):
    """Retrieve a previously cached geocoding result."""

    conn = get_connection()

    try:
        row = conn.execute(
            """
            SELECT latitude, longitude, display_name
            FROM geocoding_cache
            WHERE query_key = ?
            """,
            (query_key,),
        ).fetchone()

        return dict(row) if row else None

    finally:
        conn.close()


def save_geocoding_cache(query_key, result):
    """Save a successful geocoding result."""

    conn = get_connection()

    try:
        with conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO geocoding_cache (
                    query_key,
                    latitude,
                    longitude,
                    display_name
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    query_key,
                    result["latitude"],
                    result["longitude"],
                    result["display_name"],
                ),
            )

    finally:
        conn.close()


def init_db(seed_sports=True) -> None:
    """Create database tables and update older database columns."""

    schema_file = next(
        (p for p in SCHEMA_CANDIDATES if p.exists()),
        None
    )

    if schema_file is None:
        raise FileNotFoundError(
            "schema.sql not found. Looked in: "
            + ", ".join(str(p) for p in SCHEMA_CANDIDATES)
        )

    with get_connection() as conn:

        conn.executescript(
            schema_file.read_text(encoding="utf-8")
        )

        # Audit integrity migration; existing records remain unsigned.
        audit_cols = [
            row["name"]
            for row in conn.execute("PRAGMA table_info(audit_events)")
        ]

        if "integrity_hash" not in audit_cols:
            conn.execute(
                "ALTER TABLE audit_events ADD COLUMN integrity_hash TEXT"
            )

        # Venue description migration
        venue_cols = [
            r["name"]
            for r in conn.execute("PRAGMA table_info(venues)")
        ]

        if "description" not in venue_cols:
            conn.execute(
                "ALTER TABLE venues ADD COLUMN description TEXT"
            )

        # User last login migration
        user_cols = [
            r["name"]
            for r in conn.execute("PRAGMA table_info(users)")
        ]

        if "last_login_at" not in user_cols:
            conn.execute(
                "ALTER TABLE users ADD COLUMN last_login_at TEXT"
            )

        # Account activation migration
        user_cols = [
            r["name"]
            for r in conn.execute("PRAGMA table_info(users)")
        ]

        if "is_active" not in user_cols:
            conn.execute("""
                ALTER TABLE users
                ADD COLUMN is_active INTEGER NOT NULL DEFAULT 1
            """)

        # Login protection migration
        user_cols = [
            r["name"]
            for r in conn.execute("PRAGMA table_info(users)")
        ]

        if "failed_login_attempts" not in user_cols:
            conn.execute("""
                ALTER TABLE users
                ADD COLUMN failed_login_attempts INTEGER NOT NULL DEFAULT 0
            """)

        if "locked_until" not in user_cols:
            conn.execute("""
                ALTER TABLE users
                ADD COLUMN locked_until TEXT
            """)

        # User role constraint migration
        role_table = conn.execute("""
            SELECT sql
            FROM sqlite_master
            WHERE type = 'table' AND name = 'users'
        """).fetchone()

        if role_table and (
            "'auditor'" not in role_table["sql"]
            or "'sports_organizer'" not in role_table["sql"]
        ):
            conn.execute("PRAGMA foreign_keys = OFF")

            try:
                conn.execute("BEGIN IMMEDIATE")

                conn.execute("""
                    CREATE TABLE users_new (
                        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT NOT NULL UNIQUE,
                        email TEXT NOT NULL UNIQUE,
                        password_hash TEXT NOT NULL,
                        full_name TEXT NOT NULL,
                        municipality TEXT,
                        bio TEXT,
                        role TEXT NOT NULL DEFAULT 'user'
                            CHECK (role IN (
                                'user',
                                'admin',
                                'auditor',
                                'sports_organizer'
                            )),
                        created_at TEXT NOT NULL DEFAULT (datetime('now')),
                        last_login_at TEXT,
                        is_active INTEGER NOT NULL DEFAULT 1,
                        failed_login_attempts INTEGER NOT NULL DEFAULT 0,
                        locked_until TEXT
                    )
                """)

                conn.execute("""
                    INSERT INTO users_new (
                        user_id, username, email, password_hash,
                        full_name, municipality, bio, role,
                        created_at, last_login_at, is_active,
                        failed_login_attempts, locked_until
                    )
                    SELECT
                        user_id, username, email, password_hash,
                        full_name, municipality, bio, role,
                        created_at, last_login_at, is_active,
                        failed_login_attempts, locked_until
                    FROM users
                """)

                conn.execute("DROP TABLE users")
                conn.execute("ALTER TABLE users_new RENAME TO users")
                conn.commit()

                print("User role constraint migration completed.")

            except Exception:
                conn.rollback()
                raise

            finally:
                conn.execute("PRAGMA foreign_keys = ON")

        # Connection request notification migrations
        connection_cols = [
            r["name"]
            for r in conn.execute(
                "PRAGMA table_info(connection_requests)"
            )
        ]

        if connection_cols:

            if "is_read" not in connection_cols:
                conn.execute("""
                    ALTER TABLE connection_requests
                    ADD COLUMN is_read INTEGER NOT NULL DEFAULT 0
                """)

            if "sender_is_read" not in connection_cols:
                conn.execute("""
                    ALTER TABLE connection_requests
                    ADD COLUMN sender_is_read INTEGER NOT NULL DEFAULT 0
                """)

        # Seed RBAC roles
        roles = [
            ("user", "Standard registered user"),
            ("admin", "System administrator"),
            ("auditor", "Read-only audit access"),
            ("sports_organizer", "Sports event management"),
        ]

        conn.executemany(
            """
            INSERT OR IGNORE INTO roles (role_name, description)
            VALUES (?, ?)
            """,
            roles,
        )

        # Seed RBAC permissions
        permission_names = [
            "view_dashboard",
            "view_venues",
            "manage_own_profile",
            "find_partners",
            "create_partner_post",
            "submit_venue",
            "review_venues",
            "manage_users",
            "view_audit_logs",
            "view_sports_events",
            "create_sports_events",
            "manage_own_sports_events",
        ]

        conn.executemany(
            """
            INSERT OR IGNORE INTO permissions (permission_name)
            VALUES (?)
            """,
            [(name,) for name in permission_names],
        )

        # Seed role-permission assignments
        role_permission_map = {
            "user": {
                "view_dashboard",
                "view_venues",
                "view_sports_events",
                "manage_own_profile",
                "find_partners",
                "create_partner_post",
                "submit_venue",
            },
            "auditor": {
                "view_dashboard",
                "view_audit_logs",
            },
            "sports_organizer": {
                "view_dashboard",
                "view_venues",
                "manage_own_profile",
                "view_sports_events",
                "create_sports_events",
                "manage_own_sports_events",
            },
            "admin": set(permission_names) - {"view_audit_logs"},
        }

        for role_name, assigned_permissions in role_permission_map.items():
            role_row = conn.execute(
                "SELECT role_id FROM roles WHERE role_name = ?",
                (role_name,),
            ).fetchone()

            for permission_name in assigned_permissions:
                permission_row = conn.execute(
                    """
                    SELECT permission_id
                    FROM permissions
                    WHERE permission_name = ?
                    """,
                    (permission_name,),
                ).fetchone()

                conn.execute(
                    """
                    INSERT OR IGNORE INTO role_permissions (
                        role_id, permission_id
                    )
                    VALUES (?, ?)
                    """,
                    (role_row["role_id"], permission_row["permission_id"]),
                )

        # Admin accounts must not receive audit-log access.
        conn.execute(
            """
            DELETE FROM role_permissions
            WHERE role_id = (
                SELECT role_id FROM roles WHERE role_name = 'admin'
            )
            AND permission_id = (
                SELECT permission_id FROM permissions
                WHERE permission_name = 'view_audit_logs'
            )
            """
        )

        # Seed sports
        if seed_sports:
            conn.executemany(
                "INSERT OR IGNORE INTO sports (name) VALUES (?)",
                [(sport,) for sport in DEFAULT_SPORTS],
            )


# =====================================================
# PASSWORD HASHING
# =====================================================

def _bcrypt_input(password: str) -> bytes:
    return hashlib.sha256(
        b"KawatCamSur bcrypt v1:" +
        password.encode("utf-8")
    ).digest()


def _hash_password(password: str) -> str:
    hashed = bcrypt.hashpw(
        _bcrypt_input(password),
        bcrypt.gensalt(rounds=12)
    ).decode("ascii")

    return f"bcrypt_sha256${hashed}"


def _verify_password(password: str, stored: str) -> bool:

    try:
        if stored.startswith("bcrypt_sha256$"):
            hashed = stored.split("$", 1)[1].encode("ascii")
            return bcrypt.checkpw(
                _bcrypt_input(password),
                hashed
            )

        if stored.startswith("pbkdf2_sha256$"):
            _, iterations, salt, digest = stored.split("$")

            check = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                salt.encode("utf-8"),
                int(iterations)
            ).hex()

            return hmac.compare_digest(check, digest)

        return False

    except (
        ValueError,
        TypeError,
        AttributeError,
        UnicodeError
    ):
        return False


# =====================================================
# AUDIT LOG
# =====================================================

def log_event(
    action,
    user_id=None,
    entity_type=None,
    entity_id=None,
    details=None
):
    with get_connection() as conn:
        _insert_audit_event(
            conn,
            user_id,
            action,
            entity_type,
            entity_id,
            details,
        )


def require_existing_user(user_id):

    if user_id is None:
        raise PermissionError("Authenticated user required.")

    with get_connection() as conn:
        row = conn.execute(
            "SELECT user_id FROM users WHERE user_id = ?",
            (user_id,),
        ).fetchone()

    if row is None:
        raise PermissionError("User account not found.")

    return True


def require_admin_user(user_id):

    if user_id is None:
        raise PermissionError("Administrator access required.")

    with get_connection() as conn:
        row = conn.execute(
            "SELECT role FROM users WHERE user_id = ?",
            (user_id,),
        ).fetchone()

    if row is None or row["role"] != "admin":
        raise PermissionError("Administrator access required.")

    return True


def require_user_permission(user_id, permission):
    """Require an active account with a database-assigned permission."""

    if (
        isinstance(user_id, bool)
        or not isinstance(user_id, int)
        or user_id <= 0
    ):
        raise PermissionError("Authenticated user required.")

    with get_connection() as conn:
        user = conn.execute(
            "SELECT user_id, role, is_active FROM users WHERE user_id = ?",
            (user_id,),
        ).fetchone()

    if user is None or user["is_active"] != 1:
        raise PermissionError("Active account required.")

    from app.rbac import require_permission

    require_permission(dict(user), permission)
    return True


# =====================================================
# ADMIN REPORTS
# =====================================================

def list_users(acting_user_id):

    require_admin_user(acting_user_id)

    with get_connection() as conn:
        return [
            dict(r)
            for r in conn.execute("""
                SELECT
                    user_id,
                    username,
                    email,
                    full_name,
                    role,
                    is_active,
                    created_at
                FROM users
                ORDER BY created_at DESC
            """)
        ]


def set_user_active(user_id, is_active, admin_id):

    require_admin_user(admin_id)

    if is_active not in (0, 1, False, True):
        raise ValueError("Invalid account status.")

    is_active = int(is_active)

    if user_id == admin_id and not is_active:
        raise ValueError(
            "You cannot deactivate your own account."
        )

    with get_connection() as conn:

        target = conn.execute(
            """
            SELECT user_id, role, is_active
            FROM users
            WHERE user_id = ?
            """,
            (user_id,),
        ).fetchone()

        if target is None:
            raise ValueError("User account not found.")

        if target["is_active"] == is_active:
            return True

        if target["role"] == "admin" and not is_active:

            active_admins = conn.execute("""
                SELECT COUNT(*)
                FROM users
                WHERE role = 'admin' AND is_active = 1
            """).fetchone()[0]

            if active_admins <= 1:
                raise ValueError(
                    "The last active administrator cannot be deactivated."
                )

        conn.execute(
            "UPDATE users SET is_active = ? WHERE user_id = ?",
            (is_active, user_id),
        )

        if not is_active:
            conn.execute(
                """
                UPDATE user_sessions
                SET revoked_at = datetime('now')
                WHERE user_id = ? AND revoked_at IS NULL
                """,
                (user_id,),
            )

    action = (
        "account_activated"
        if is_active
        else "account_deactivated"
    )

    log_event(action, admin_id, "user", user_id)

    return True


def set_user_role(user_id, new_role, admin_id):

    require_admin_user(admin_id)

    if new_role not in (
        "admin",
        "user",
        "auditor",
        "sports_organizer",
    ):
        raise ValueError("Invalid user role.")

    if user_id == admin_id and new_role != "admin":
        raise ValueError("You cannot demote your own account.")

    with get_connection() as conn:

        target = conn.execute(
            """
            SELECT user_id, role, is_active
            FROM users
            WHERE user_id = ?
            """,
            (user_id,),
        ).fetchone()

        if target is None:
            raise ValueError("User account not found.")

        if target["role"] == new_role:
            return True

        if (
            target["role"] == "admin"
            and new_role != "admin"
            and target["is_active"] == 1
        ):

            active_admins = conn.execute("""
                SELECT COUNT(*)
                FROM users
                WHERE role = 'admin' AND is_active = 1
            """).fetchone()[0]

            if active_admins <= 1:
                raise ValueError(
                    "The last active administrator cannot be demoted."
                )

        conn.execute(
            "UPDATE users SET role = ? WHERE user_id = ?",
            (new_role, user_id),
        )

        conn.execute(
            """
            UPDATE user_sessions
            SET revoked_at = datetime('now')
            WHERE user_id = ? AND revoked_at IS NULL
            """,
            (user_id,),
        )

    log_event(
        "user_role_changed",
        admin_id,
        "user",
        user_id,
        f"New role: {new_role}",
    )

    return True


def get_login_records(acting_user_id, limit=50):
    require_admin_user(acting_user_id)

    with get_connection() as conn:
        records = [
            dict(r)
            for r in conn.execute("""
                SELECT
                    e.event_id,
                    e.user_id,
                    e.action,
                    e.entity_type,
                    e.entity_id,
                    e.created_at,
                    e.details,
                    e.integrity_hash,
                    u.username,
                    u.email
                FROM audit_events e
                LEFT JOIN users u ON u.user_id = e.user_id
                WHERE e.action IN (
                    'register',
                    'login',
                    'login_failed'
                )
                ORDER BY e.event_id DESC
                LIMIT ?
            """, (limit,))
        ]

    return _add_audit_integrity_status(records)

def get_audit_records(acting_user_id, limit=100, account_id=None):
    require_admin_user(acting_user_id)

    if account_id is not None and (
        not isinstance(account_id, int)
        or isinstance(account_id, bool)
        or account_id <= 0
    ):
        raise ValueError("Invalid account ID.")

    if limit is not None and (
        not isinstance(limit, int)
        or isinstance(limit, bool)
        or limit <= 0
    ):
        raise ValueError("Limit must be a positive integer or None.")

    query = """
        SELECT
            e.event_id,
            e.user_id,
            e.action,
            e.entity_type,
            e.entity_id,
            e.details,
            e.created_at,
            e.integrity_hash,
            actor.username AS actor_username,
            actor.email AS actor_email,
            target.username AS target_username,
            target.email AS target_email
        FROM audit_events e
        LEFT JOIN users actor
            ON actor.user_id = e.user_id
        LEFT JOIN users target
            ON e.entity_type = 'user'
            AND target.user_id = e.entity_id
    """

    params = []

    if account_id is not None:
        query += """
            WHERE e.user_id = ?
               OR (e.entity_type = 'user' AND e.entity_id = ?)
        """
        params.extend([account_id, account_id])

    query += " ORDER BY e.event_id DESC"

    if limit is not None:
        query += " LIMIT ?"
        params.append(limit)

    with get_connection() as conn:
        records = [
            dict(r)
            for r in conn.execute(query, params)
        ]

    return _add_audit_integrity_status(records)

def list_users_for_auditor(acting_user_id):
    """Return account details for an authorized, read-only auditor."""

    if (
        isinstance(acting_user_id, bool)
        or not isinstance(acting_user_id, int)
        or acting_user_id <= 0
    ):
        raise PermissionError("Auditor access required.")

    require_user_permission(acting_user_id, "view_audit_logs")

    with get_connection() as conn:
        auditor = conn.execute(
            "SELECT role, is_active FROM users WHERE user_id = ?",
            (acting_user_id,),
        ).fetchone()

        if (
            auditor is None
            or auditor["role"] != "auditor"
            or auditor["is_active"] != 1
        ):
            raise PermissionError("Auditor access required.")

        return [
            dict(row)
            for row in conn.execute("""
                SELECT
                    user_id,
                    username,
                    email,
                    full_name,
                    role,
                    is_active,
                    created_at
                FROM users
                ORDER BY created_at DESC
            """)
        ]


def get_audit_records_for_auditor(acting_user_id, limit=100):
    """Return audit records to an authorized, read-only auditor."""

    if (
        not isinstance(acting_user_id, int)
        or isinstance(acting_user_id, bool)
        or acting_user_id <= 0
    ):
        raise PermissionError("Auditor access required.")

    require_user_permission(acting_user_id, "view_audit_logs")

    with get_connection() as conn:
        user = conn.execute(
            "SELECT role, is_active FROM users WHERE user_id = ?",
            (acting_user_id,),
        ).fetchone()

        if (
            user is None
            or user["role"] != "auditor"
            or not user["is_active"]
        ):
            raise PermissionError("Auditor access required.")

        if limit is not None and (
            not isinstance(limit, int)
            or isinstance(limit, bool)
            or limit <= 0
        ):
            raise ValueError(
                "Limit must be a positive integer or None."
            )

        query = """
            SELECT
                e.event_id,
                e.user_id,
                e.action,
                e.entity_type,
                e.entity_id,
                e.details,
                e.created_at,
                e.integrity_hash,
                actor.username AS actor_username,
                actor.email AS actor_email,
                target.username AS target_username,
                target.email AS target_email
            FROM audit_events e
            LEFT JOIN users actor
                ON actor.user_id = e.user_id
            LEFT JOIN users target
                ON e.entity_type = 'user'
                AND target.user_id = e.entity_id
            ORDER BY e.event_id DESC
        """

        params = []

        if limit is not None:
            query += " LIMIT ?"
            params.append(limit)

        records = [
            dict(record)
            for record in conn.execute(query, params)
        ]

    return _add_audit_integrity_status(records)

# =====================================================
# USERS AND LOGIN
# =====================================================

def register_user(
    username,
    email,
    password,
    full_name,
    municipality=None
) -> int:
    if not isinstance(username, str) or not username.strip():
        raise ValueError("Username is required.")

    if not isinstance(email, str) or not email.strip():
        raise ValueError("A valid email address is required.")

    if not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email.strip(),
    ):
        raise ValueError("A valid email address is required.")

    if not isinstance(full_name, str) or not full_name.strip():
        raise ValueError("Full name is required.")

    if not isinstance(password, str) or len(password) < 8:
        raise ValueError("Password must be at least 8 characters.")

    if municipality is not None and not isinstance(municipality, str):
        raise ValueError("Invalid municipality.")

    username = username.strip()
    email = email.strip().lower()
    full_name = full_name.strip()
    municipality = municipality.strip() if municipality else None

    try:
        with get_connection() as conn:
            cur = conn.execute(
                """
                INSERT INTO users
                (username, email, password_hash, full_name, municipality)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    username,
                    email,
                    _hash_password(password),
                    full_name,
                    municipality,
                ),
            )

            user_id = cur.lastrowid

    except sqlite3.IntegrityError:
        raise ValueError("Username or email is already taken.")

    log_event("register", user_id, "user", user_id)

    return user_id


class LoginLockedError(Exception):
    """Raised when an account is temporarily locked after failed logins."""

    def __init__(self, remaining_seconds):
        self.remaining_seconds = max(1, int(remaining_seconds))
        super().__init__("Too many failed login attempts. Please try again later.")


def authenticate_user(username_or_email, password):

    ident = (username_or_email or "").strip()
    user = None
    user_id = None
    locked_remaining = None

    now = datetime.now(UTC)

    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE")

        row = conn.execute(
            """
            SELECT *
            FROM users
            WHERE username = ? OR email = ?
            """,
            (ident, ident.lower()),
        ).fetchone()

        if row:
            user_id = row["user_id"]

        if row and row["is_active"] == 1:
            locked_until = row["locked_until"]

            if locked_until:
                lock_time = datetime.fromisoformat(
                    locked_until
                )

                if lock_time.tzinfo is None:
                    lock_time = lock_time.replace(tzinfo=UTC)

                if lock_time > now:
                    locked_remaining = (
                        lock_time - now
                    ).total_seconds()
                else:
                    conn.execute(
                        """
                        UPDATE users
                        SET failed_login_attempts = 0,
                            locked_until = NULL
                        WHERE user_id = ?
                        """,
                        (user_id,),
                    )

            if locked_remaining is None:
                if _verify_password(password, row["password_hash"]):
                    old_hash = row["password_hash"]

                    if old_hash.startswith("pbkdf2_sha256$"):
                        new_hash = _hash_password(password)

                        conn.execute(
                            """
                            UPDATE users
                            SET password_hash = ?
                            WHERE user_id = ?
                            AND password_hash = ?
                            """,
                            (new_hash, user_id, old_hash),
                        )

                    conn.execute(
                        """
                        UPDATE users
                        SET failed_login_attempts = 0,
                            locked_until = NULL
                        WHERE user_id = ?
                        """,
                        (user_id,),
                    )

                    user = dict(row)
                    user.pop("password_hash", None)

                else:
                    attempts = row["failed_login_attempts"] + 1

                    if attempts >= MAX_FAILED_LOGIN_ATTEMPTS:
                        lock_until = now + timedelta(
                            seconds=LOGIN_LOCKOUT_SECONDS
                        )

                        conn.execute(
                            """
                            UPDATE users
                            SET failed_login_attempts = ?,
                                locked_until = ?
                            WHERE user_id = ?
                            """,
                            (attempts, lock_until.isoformat(), user_id),
                        )

                        locked_remaining = LOGIN_LOCKOUT_SECONDS

                    else:
                        conn.execute(
                            """
                            UPDATE users
                            SET failed_login_attempts = ?
                            WHERE user_id = ?
                            """,
                            (attempts, user_id),
                        )

    if user is not None:
        log_event("login", user_id, "user", user_id)
        return user

    if locked_remaining is not None:
        log_event(
            "login_locked",
            user_id,
            details=f"Account temporarily locked; remaining seconds: {int(locked_remaining)}",
        )
        raise LoginLockedError(locked_remaining)

    log_event(
        "login_failed",
        user_id,
        details=f"identifier: {ident}"
    )

    return None


# =====================================================
# LAST LOGIN AND INACTIVITY
# =====================================================

def touch_last_login(user_id):

    with get_connection() as conn:
        conn.execute(
            """
            UPDATE users
            SET last_login_at = datetime('now')
            WHERE user_id = ?
            """,
            (user_id,),
        )


def list_inactive_players(days=INACTIVE_DAYS, admin_id=None):

    require_admin_user(admin_id)

    if (
        not isinstance(days, int)
        or isinstance(days, bool)
        or days < 0
    ):
        raise ValueError(
            "Days must be a non-negative integer."
        )

    with get_connection() as conn:
        return [
            dict(r)
            for r in conn.execute("""
                SELECT
                    user_id,
                    username,
                    full_name,
                    municipality,
                    created_at,
                    last_login_at,
                    CAST(
                        julianday('now') -
                        julianday(
                            COALESCE(last_login_at, created_at)
                        )
                        AS INTEGER
                    ) AS days_inactive
                FROM users
                WHERE role = 'user'
                AND datetime(
                    COALESCE(last_login_at, created_at)
                ) <= datetime('now', ?)
                ORDER BY COALESCE(last_login_at, created_at)
            """, (f"-{days} days",))
        ]


def get_user(user_id):

    with get_connection() as conn:
        row = conn.execute("""
            SELECT
                user_id,
                username,
                email,
                full_name,
                municipality,
                bio,
                role,
                created_at,
                is_active
            FROM users
            WHERE user_id = ?
        """, (user_id,)).fetchone()

    if row is None:
        return None

    user = dict(row)
    user["bio"] = decrypt_data(user["bio"])

    return user


# =====================================================
# USER SESSION MANAGEMENT
# =====================================================

def create_user_session(user_id, expires_in_days=7):
    """Create a session and return its raw token."""
    if not isinstance(expires_in_days, int) or expires_in_days < 1:
        raise ValueError("Session expiration must be at least one day.")

    require_existing_user(user_id)

    with get_connection() as conn:
        active_user = conn.execute(
            "SELECT is_active FROM users WHERE user_id = ?",
            (user_id,),
        ).fetchone()

    if active_user is None or active_user["is_active"] != 1:
        raise PermissionError("Active account required to create a session.")

    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO user_sessions (user_id, token_hash, expires_at)
            VALUES (?, ?, datetime('now', ?))
            """,
            (user_id, token_hash, f"+{expires_in_days} days"),
        )

    return token


def validate_user_session(token):
    """Validate a session token and update its last activity."""
    if not isinstance(token, str) or not token:
        return None

    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()

    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT s.session_id, s.user_id
            FROM user_sessions AS s
            JOIN users AS u ON u.user_id = s.user_id
            WHERE s.token_hash = ?
              AND s.revoked_at IS NULL
              AND datetime(s.expires_at) > datetime('now')
              AND u.is_active = 1
            """,
            (token_hash,),
        ).fetchone()

        if row is None:
            return None

        conn.execute(
            """
            UPDATE user_sessions
            SET last_activity_at = datetime('now')
            WHERE session_id = ?
            """,
            (row["session_id"],),
        )

        user = conn.execute(
            """
            SELECT user_id, username, email, full_name,
                   municipality, bio, role, created_at, is_active
            FROM users
            WHERE user_id = ?
            """,
            (row["user_id"],),
        ).fetchone()

    if user is None:
        return None

    user_data = dict(user)
    user_data["bio"] = decrypt_data(user_data["bio"])

    return user_data


def list_user_sessions(admin_id, user_id=None):
    """List sessions for administrators, optionally for one user."""
    require_admin_user(admin_id)

    query = """
        SELECT
            s.session_id,
            s.user_id,
            u.username,
            u.full_name,
            s.created_at,
            s.last_activity_at,
            s.expires_at,
            s.revoked_at
        FROM user_sessions AS s
        JOIN users AS u ON u.user_id = s.user_id
    """
    params = []

    if user_id is not None:
        query += " WHERE s.user_id = ?"
        params.append(user_id)

    query += " ORDER BY s.created_at DESC"

    with get_connection() as conn:
        return [dict(row) for row in conn.execute(query, params)]


def revoke_session_token(token):
    """Revoke the session associated with a raw session token."""
    if not isinstance(token, str) or not token:
        return False

    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()

    with get_connection() as conn:
        cursor = conn.execute(
            """
            UPDATE user_sessions
            SET revoked_at = datetime('now')
            WHERE token_hash = ?
              AND revoked_at IS NULL
            """,
            (token_hash,),
        )

    return cursor.rowcount > 0


def revoke_user_session(session_id, admin_id):
    """Revoke one session. Administrator access required."""
    require_admin_user(admin_id)

    with get_connection() as conn:
        cursor = conn.execute(
            """
            UPDATE user_sessions
            SET revoked_at = datetime('now')
            WHERE session_id = ?
              AND revoked_at IS NULL
            """,
            (session_id,),
        )

    if cursor.rowcount:
        log_event(
            "session_revoked",
            admin_id,
            "user_session",
            session_id,
        )

    return cursor.rowcount > 0


def revoke_user_sessions(user_id, admin_id=None):
    """Revoke all active sessions belonging to an account."""
    if admin_id is not None:
        require_admin_user(admin_id)
    else:
        require_existing_user(user_id)

    with get_connection() as conn:
        cursor = conn.execute(
            """
            UPDATE user_sessions
            SET revoked_at = datetime('now')
            WHERE user_id = ?
              AND revoked_at IS NULL
            """,
            (user_id,),
        )

    return cursor.rowcount


# =====================================================
# SPORTS AND PREFERENCES
# =====================================================

def list_sports():

    with get_connection() as conn:
        return [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM sports ORDER BY name"
            )
        ]


def set_sport_preference(
    user_id,
    sport_id,
    skill_level="beginner",
    acting_user_id=None
):

    if acting_user_id is None:
        raise PermissionError("Authenticated user required.")

    if acting_user_id != user_id:
        raise PermissionError(
            "You can only update your own sport preferences."
        )

    require_existing_user(acting_user_id)

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO sports_preferences
            (user_id, sport_id, skill_level)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, sport_id)
            DO UPDATE SET skill_level = excluded.skill_level
        """, (user_id, sport_id, skill_level))


def get_user_sports(user_id):

    with get_connection() as conn:
        return [
            dict(r)
            for r in conn.execute("""
                SELECT
                    s.sport_id,
                    s.name,
                    sp.skill_level
                FROM sports_preferences sp
                JOIN sports s
                    ON s.sport_id = sp.sport_id
                WHERE sp.user_id = ?
                ORDER BY s.name
            """, (user_id,))
        ]


# =====================================================
# SPORTS EVENT MANAGEMENT
# =====================================================

def _require_sports_event_manager(user_id):
    require_user_permission(user_id, "manage_own_sports_events")

    with get_connection() as conn:
        user = conn.execute(
            "SELECT role FROM users WHERE user_id = ?",
            (user_id,),
        ).fetchone()

    if user is None or user["role"] not in ("sports_organizer", "admin"):
        raise PermissionError("Sports Organizer or Admin access required.")

    return user["role"]


def _validate_sports_event(
    title, sport_id, event_type, location,
    event_date, start_time, end_time=None
):
    if not isinstance(title, str) or not title.strip():
        raise ValueError("Event title is required.")

    if (
        isinstance(sport_id, bool)
        or not isinstance(sport_id, int)
        or sport_id < 1
    ):
        raise ValueError("Select a valid sport.")

    if not isinstance(event_type, str) or event_type not in ("tournament", "match"):
        raise ValueError("Event type must be tournament or match.")

    if not isinstance(location, str) or not location.strip():
        raise ValueError("Event location is required.")

    if not isinstance(event_date, str):
        raise ValueError("Event date must use YYYY-MM-DD format.")  # noqa: TRY004

    event_date = event_date.strip()
    try:
        parsed_date = datetime.strptime(event_date, "%Y-%m-%d")
        if parsed_date.strftime("%Y-%m-%d") != event_date:
            raise ValueError
    except ValueError:
        raise ValueError("Event date must be a valid YYYY-MM-DD date.")

    if not isinstance(start_time, str):
        raise ValueError("Start time must use HH:MM format.")  # noqa: TRY004

    start_time = start_time.strip()
    try:
        parsed_start = datetime.strptime(start_time, "%H:%M")
        if parsed_start.strftime("%H:%M") != start_time:
            raise ValueError
    except ValueError:
        raise ValueError("Start time must be a valid HH:MM time.")

    if end_time is not None:
        if not isinstance(end_time, str):
            raise ValueError("End time must use HH:MM format.")

        end_time = end_time.strip() or None

        if end_time is not None:
            try:
                parsed_end = datetime.strptime(end_time, "%H:%M")
                if parsed_end.strftime("%H:%M") != end_time:
                    raise ValueError
            except ValueError:
                raise ValueError("End time must be a valid HH:MM time.")

            if parsed_end <= parsed_start:
                raise ValueError("End time must be later than start time.")

    return (
        title.strip(),
        sport_id,
        event_type,
        location.strip(),
        event_date,
        start_time,
        end_time,
    )


def create_sports_event(
    acting_user_id,
    title,
    sport_id,
    event_type,
    location,
    event_date,
    start_time,
    description=None,
    end_time=None,
):
    _require_sports_event_manager(acting_user_id)
    require_user_permission(acting_user_id, "create_sports_events")

    values = _validate_sports_event(
        title, sport_id, event_type, location,
        event_date, start_time, end_time,
    )

    title, sport_id, event_type, location, event_date, start_time, end_time = values

    with get_connection() as conn:
        sport = conn.execute(
            "SELECT sport_id FROM sports WHERE sport_id = ?",
            (sport_id,),
        ).fetchone()

        if sport is None:
            raise ValueError("Selected sport does not exist.")

        cursor = conn.execute("""
            INSERT INTO sports_events (
                title, sport_id, event_type, description,
                location, event_date, start_time, end_time,
                organizer_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            title, sport_id, event_type,
            description.strip() if isinstance(description, str) and description.strip() else None,
            location, event_date, start_time, end_time,
            acting_user_id,
        ))
        event_id = cursor.lastrowid

    log_event(
        "sports_event_created",
        acting_user_id,
        "sports_event",
        event_id,
        title,
    )
    return event_id


def list_published_sports_events():
    with get_connection() as conn:
        return [
            dict(row)
            for row in conn.execute("""
                SELECT
                    e.*,
                    s.name AS sport,
                    u.full_name AS organizer_name
                FROM sports_events e
                JOIN sports s ON s.sport_id = e.sport_id
                JOIN users u ON u.user_id = e.organizer_id
                WHERE e.status = 'published'
                ORDER BY e.event_date, e.start_time
            """)
        ]


def list_own_sports_events(acting_user_id):
    role = _require_sports_event_manager(acting_user_id)

    with get_connection() as conn:
        if role == "admin":
            rows = conn.execute("""
                SELECT e.*, s.name AS sport, u.full_name AS organizer_name
                FROM sports_events e
                JOIN sports s ON s.sport_id = e.sport_id
                JOIN users u ON u.user_id = e.organizer_id
                ORDER BY e.event_date DESC, e.start_time DESC
            """)
        else:
            rows = conn.execute("""
                SELECT e.*, s.name AS sport, u.full_name AS organizer_name
                FROM sports_events e
                JOIN sports s ON s.sport_id = e.sport_id
                JOIN users u ON u.user_id = e.organizer_id
                WHERE e.organizer_id = ?
                ORDER BY e.event_date DESC, e.start_time DESC
            """, (acting_user_id,))

        return [dict(row) for row in rows]


def update_sports_event(
    event_id,
    acting_user_id,
    title,
    sport_id,
    event_type,
    location,
    event_date,
    start_time,
    description=None,
    end_time=None,
    status="published",
):
    role = _require_sports_event_manager(acting_user_id)

    if isinstance(event_id, bool) or not isinstance(event_id, int) or event_id < 1:
        raise ValueError("Invalid event ID.")

    if status not in ("published", "cancelled"):
        raise ValueError("Invalid event status.")

    values = _validate_sports_event(
        title, sport_id, event_type, location,
        event_date, start_time, end_time,
    )

    title, sport_id, event_type, location, event_date, start_time, end_time = values

    with get_connection() as conn:
        event = conn.execute(
            "SELECT organizer_id FROM sports_events WHERE event_id = ?",
            (event_id,),
        ).fetchone()

        if event is None:
            raise ValueError("Sports event not found.")

        if role != "admin" and event["organizer_id"] != acting_user_id:
            raise PermissionError("You can only manage your own sports events.")

        sport = conn.execute(
            "SELECT sport_id FROM sports WHERE sport_id = ?",
            (sport_id,),
        ).fetchone()

        if sport is None:
            raise ValueError("Selected sport does not exist.")

        conn.execute("""
            UPDATE sports_events
            SET title = ?,
                sport_id = ?,
                event_type = ?,
                description = ?,
                location = ?,
                event_date = ?,
                start_time = ?,
                end_time = ?,
                status = ?,
                updated_at = datetime('now')
            WHERE event_id = ?
        """, (
            title, sport_id, event_type,
            description.strip() if isinstance(description, str) and description.strip() else None,
            location, event_date, start_time, end_time,
            status, event_id,
        ))

    log_event(
        "sports_event_updated",
        acting_user_id,
        "sports_event",
        event_id,
        title,
    )
    return True


def delete_sports_event(event_id, acting_user_id):
    role = _require_sports_event_manager(acting_user_id)

    if isinstance(event_id, bool) or not isinstance(event_id, int) or event_id < 1:
        raise ValueError("Invalid event ID.")

    with get_connection() as conn:
        event = conn.execute(
            "SELECT organizer_id, title FROM sports_events WHERE event_id = ?",
            (event_id,),
        ).fetchone()

        if event is None:
            raise ValueError("Sports event not found.")

        if role != "admin" and event["organizer_id"] != acting_user_id:
            raise PermissionError("You can only delete your own sports events.")

        title = event["title"]
        conn.execute(
            "DELETE FROM sports_events WHERE event_id = ?",
            (event_id,),
        )

    log_event(
        "sports_event_deleted",
        acting_user_id,
        "sports_event",
        event_id,
        title,
    )
    return True


def is_user_profile_complete(user_id):
    """Check whether the user has completed their profile."""

    if not user_id:
        return False

    user = get_user(user_id)

    if not user:
        return False

    sports = get_user_sports(user_id)

    required_fields = [
        user.get("full_name"),
        user.get("municipality"),
    ]

    if not all(
        isinstance(value, str) and value.strip()
        for value in required_fields
    ):
        return False

    if not sports:
        return False

    valid_skills = {
        "beginner",
        "intermediate",
        "advanced",
    }

    has_valid_skill = any(
        (sport.get("skill_level") or "").lower()
        in valid_skills
        for sport in sports
    )

    return has_valid_skill


# =====================================================
# VENUES AND RECOMMENDATIONS
# =====================================================

def get_or_create_sport(name):

    name = " ".join(name.split())

    with get_connection() as conn:

        row = conn.execute(
            """
            SELECT sport_id
            FROM sports
            WHERE name = ? COLLATE NOCASE
            """,
            (name,),
        ).fetchone()

        if row:
            return row["sport_id"]

        return conn.execute(
            "INSERT INTO sports (name) VALUES (?)",
            (name,),
        ).lastrowid


def add_venue(
    name,
    added_by,
    sport_ids,
    address=None,
    municipality=None,
    latitude=None,
    longitude=None,
    venue_type=None,
    description=None
) -> int:
    """Submit a venue for administrator approval."""

    import math

    require_user_permission(added_by, "submit_venue")

    if not isinstance(name, str) or not name.strip():
        raise ValueError("Venue name is required.")

    name = name.strip()

    text_fields = {
        "address": address,
        "municipality": municipality,
        "venue_type": venue_type,
        "description": description,
    }

    for field_name, value in text_fields.items():
        if value is not None and not isinstance(value, str):
            raise ValueError(f"Invalid {field_name}.")

    address = address.strip() if address is not None else None
    municipality = municipality.strip() if municipality is not None else None
    venue_type = venue_type.strip() if venue_type is not None else None
    description = description.strip() if description is not None else None

    if not isinstance(sport_ids, (list, tuple, set)) or not sport_ids:
        raise ValueError("At least one valid sport is required.")

    if any(
        isinstance(sid, bool) or not isinstance(sid, int) or sid <= 0
        for sid in sport_ids
    ):
        raise ValueError("Invalid sport selection.")

    sport_ids = list(dict.fromkeys(sport_ids))

    if (latitude is None) != (longitude is None):
        raise ValueError("Both latitude and longitude are required.")

    if latitude is not None:
        if (
            isinstance(latitude, bool)
            or not isinstance(latitude, (int, float))
            or not math.isfinite(latitude)
            or not -90 <= latitude <= 90
        ):
            raise ValueError("Invalid latitude.")

        if (
            isinstance(longitude, bool)
            or not isinstance(longitude, (int, float))
            or not math.isfinite(longitude)
            or not -180 <= longitude <= 180
        ):
            raise ValueError("Invalid longitude.")

    with get_connection() as conn:
        placeholders = ",".join("?" for _ in sport_ids)
        existing_sports = {
            row["sport_id"]
            for row in conn.execute(
                f"SELECT sport_id FROM sports WHERE sport_id IN ({placeholders})",
                sport_ids,
            ).fetchall()
        }

        if existing_sports != set(sport_ids):
            raise ValueError("One or more selected sports do not exist.")

        cur = conn.execute(
            """
            INSERT INTO venues (
                name,
                address,
                municipality,
                latitude,
                longitude,
                venue_type,
                description,
                status,
                added_by
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, 'approved', ?)
            """,
            (
                name,
                address,
                municipality,
                latitude,
                longitude,
                venue_type,
                description,
                added_by,
            ),
        )

        venue_id = cur.lastrowid

        conn.executemany(
            """
            INSERT INTO venue_sports
            (venue_id, sport_id)
            VALUES (?, ?)
            """,
            [(venue_id, sid) for sid in sport_ids],
        )

    log_event("venue_added", added_by, "venue", venue_id)

    return venue_id


def set_venue_status(venue_id, status, admin_id):

    require_admin_user(admin_id)

    if status not in ("pending", "approved", "rejected"):
        raise ValueError("Invalid venue status.")

    with get_connection() as conn:
        conn.execute(
            "UPDATE venues SET status = ? WHERE venue_id = ?",
            (status, venue_id),
        )

    log_event(
        f"venue_{status}",
        admin_id,
        "venue",
        venue_id
    )


def delete_venue(venue_id, admin_id):
    """
    Permanently delete a venue.

    Administrator access is required.
    Related venue sports, reviews, and edits are deleted
    through the database foreign-key cascade rules.
    Partner posts are preserved with venue_id set to NULL.
    """

    require_admin_user(admin_id)

    if venue_id is None:
        raise ValueError("Venue ID is required.")

    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        venue = conn.execute("""
            SELECT venue_id, name, status
            FROM venues
            WHERE venue_id = ?
        """, (venue_id,)).fetchone()

        if venue is None:
            raise ValueError(
                "Venue not found. It may already be deleted."
            )

        venue_name = venue["name"]

        # Preserve the deletion event in the audit history.
        _insert_audit_event(
            conn,
            admin_id,
            "venue_deleted",
            "venue",
            venue_id,
            f"Permanently deleted venue: {venue_name}",
        )

        # Delete the venue.
        # Related records follow the schema's foreign-key rules.
        cursor = conn.execute("""
            DELETE FROM venues
            WHERE venue_id = ?
        """, (venue_id,))

        if cursor.rowcount != 1:
            raise ValueError("Unable to delete the venue.")

        conn.commit()
        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def list_pending_venues(admin_id):

    require_admin_user(admin_id)

    return list_venues(
        status="pending",
        admin_id=admin_id
    )


# =====================================================
# VENUE EDITS
# =====================================================

def propose_venue_edit(
    venue_id,
    submitted_by,
    new_name,
    new_address=None
) -> str:

    require_existing_user(submitted_by)

    new_name = (new_name or "").strip()
    new_address = (new_address or "").strip() or None

    if not new_name:
        raise ValueError("Venue name is required.")

    with get_connection() as conn:

        venue = conn.execute(
            """
            SELECT status, added_by
            FROM venues
            WHERE venue_id = ?
            """,
            (venue_id,),
        ).fetchone()

        if venue is None:
            raise ValueError("Venue not found.")

        if venue["status"] == "rejected":
            raise ValueError(
                "A rejected venue cannot be edited."
            )

        if venue["status"] == "pending":

            if venue["added_by"] != submitted_by:
                raise PermissionError(
                    "You can only edit your own pending venue."
                )

            conn.execute(
                """
                UPDATE venues
                SET name = ?, address = ?
                WHERE venue_id = ?
                """,
                (new_name, new_address, venue_id),
            )

            outcome = "updated"

        else:

            conn.execute(
                """
                DELETE FROM venue_edits
                WHERE venue_id = ?
                AND status = 'pending'
                """,
                (venue_id,),
            )

            conn.execute(
                """
                INSERT INTO venue_edits
                (venue_id, submitted_by, new_name, new_address)
                VALUES (?, ?, ?, ?)
                """,
                (
                    venue_id,
                    submitted_by,
                    new_name,
                    new_address,
                ),
            )

            outcome = "pending_edit"

    log_event(
        "venue_updated" if outcome == "updated"
        else "venue_edit_proposed",
        submitted_by,
        "venue",
        venue_id,
    )

    return outcome


def get_pending_edit(venue_id):

    with get_connection() as conn:
        row = conn.execute("""
            SELECT *
            FROM venue_edits
            WHERE venue_id = ?
            AND status = 'pending'
        """, (venue_id,)).fetchone()

    return dict(row) if row else None


def list_pending_venue_edits(admin_id):

    require_admin_user(admin_id)

    with get_connection() as conn:
        return [
            dict(r)
            for r in conn.execute("""
                SELECT
                    e.edit_id,
                    e.venue_id,
                    e.new_name,
                    e.new_address,
                    e.created_at,
                    v.name AS current_name,
                    v.address AS current_address,
                    u.username AS submitted_by_username
                FROM venue_edits e
                JOIN venues v
                    ON v.venue_id = e.venue_id
                LEFT JOIN users u
                    ON u.user_id = e.submitted_by
                WHERE e.status = 'pending'
                ORDER BY e.created_at
            """)
        ]


def _review_venue_edit(edit_id, reviewer_id, approve):

    require_admin_user(reviewer_id)

    with get_connection() as conn:

        edit = conn.execute("""
            SELECT venue_id, new_name, new_address
            FROM venue_edits
            WHERE edit_id = ?
            AND status = 'pending'
        """, (edit_id,)).fetchone()

        if edit is None:
            raise ValueError(
                "That edit is not waiting for review."
            )

        if approve:
            conn.execute("""
                UPDATE venues
                SET name = ?, address = ?
                WHERE venue_id = ?
            """, (
                edit["new_name"],
                edit["new_address"],
                edit["venue_id"],
            ))

        conn.execute("""
            UPDATE venue_edits
            SET
                status = ?,
                reviewed_by = ?,
                reviewed_at = datetime('now')
            WHERE edit_id = ?
        """, (
            "approved" if approve else "rejected",
            reviewer_id,
            edit_id,
        ))

    log_event(
        "venue_edit_approved" if approve
        else "venue_edit_rejected",
        reviewer_id,
        "venue",
        edit["venue_id"],
    )


def approve_venue_edit(edit_id, reviewer_id):

    _review_venue_edit(
        edit_id,
        reviewer_id,
        approve=True
    )


def reject_venue_edit(edit_id, reviewer_id):

    _review_venue_edit(
        edit_id,
        reviewer_id,
        approve=False
    )


def list_venues(
    sport_id=None,
    municipality=None,
    status="approved",
    admin_id=None
):

    if status not in ("approved", "pending", "rejected"):
        raise ValueError("Invalid venue status.")

    if status != "approved":
        require_admin_user(admin_id)

    sql = """
        SELECT
            v.*,
            (
                SELECT GROUP_CONCAT(s.name, ', ')
                FROM venue_sports vs
                JOIN sports s ON s.sport_id = vs.sport_id
                WHERE vs.venue_id = v.venue_id
            ) AS sports,
            (
                SELECT ROUND(AVG(rating), 1)
                FROM venue_recommendations r
                WHERE r.venue_id = v.venue_id
            ) AS avg_rating,
            (
                SELECT COUNT(*)
                FROM venue_recommendations r
                WHERE r.venue_id = v.venue_id
            ) AS review_count
        FROM venues v
        WHERE v.status = ?
    """

    params = [status]

    if sport_id:
        sql += """
            AND v.venue_id IN (
                SELECT venue_id
                FROM venue_sports
                WHERE sport_id = ?
            )
        """
        params.append(sport_id)

    if municipality:
        sql += " AND v.municipality = ?"
        params.append(municipality)

    sql += " ORDER BY v.name"

    with get_connection() as conn:
        return [
            dict(r)
            for r in conn.execute(sql, params)
        ]


def add_recommendation(
    venue_id,
    user_id,
    rating,
    comment=None,
    acting_user_id=None
):

    if acting_user_id is None:
        raise PermissionError("Authenticated user required.")

    if acting_user_id != user_id:
        raise PermissionError(
            "You can only submit reviews using your own account."
        )

    require_existing_user(acting_user_id)

    if not isinstance(rating, int) or isinstance(rating, bool):
        raise ValueError("Rating must be an integer.")  # noqa: TRY004

    if not 1 <= rating <= 5:
        raise ValueError(
            "Rating must be between 1 and 5."
        )

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO venue_recommendations
            (venue_id, user_id, rating, comment)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(venue_id, user_id)
            DO UPDATE SET
                rating = excluded.rating,
                comment = excluded.comment,
                created_at = datetime('now')
        """, (venue_id, user_id, rating, comment))


def get_recommendations(venue_id):

    with get_connection() as conn:
        return [
            dict(r)
            for r in conn.execute("""
                SELECT r.*, u.username
                FROM venue_recommendations r
                JOIN users u ON u.user_id = r.user_id
                WHERE r.venue_id = ?
                ORDER BY r.created_at DESC
            """, (venue_id,))
        ]


# =====================================================
# PARTNER POSTS
# =====================================================

def create_partner_post(
    requester_id,
    sport_id,
    scheduled_at,
    venue_id=None,
    skill_level_wanted="any",
    slots_needed=1,
    description=None,
    acting_user_id=None
) -> int:

    if acting_user_id is None:
        raise PermissionError("Authenticated user required.")

    if acting_user_id != requester_id:
        raise PermissionError(
            "You can only create posts using your own account."
        )

    require_existing_user(acting_user_id)

    with get_connection() as conn:
        cur = conn.execute("""
            INSERT INTO partner_posts (
                requester_id,
                sport_id,
                venue_id,
                scheduled_at,
                skill_level_wanted,
                slots_needed,
                description
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            requester_id,
            sport_id,
            venue_id,
            scheduled_at,
            skill_level_wanted,
            slots_needed,
            description,
        ))

        post_id = cur.lastrowid

    log_event(
        "partner_post_created",
        requester_id,
        "partner_post",
        post_id,
    )

    return post_id


def list_open_posts(sport_id=None):

    sql = """
        SELECT
            p.*,
            s.name AS sport,
            u.username AS posted_by,
            v.name AS venue_name,
            (
                SELECT COUNT(*)
                FROM partner_responses r
                WHERE r.post_id = p.post_id
                AND r.status = 'accepted'
            ) AS accepted_count
        FROM partner_posts p
        JOIN sports s ON s.sport_id = p.sport_id
        JOIN users u ON u.user_id = p.requester_id
        LEFT JOIN venues v ON v.venue_id = p.venue_id
        WHERE p.status = 'open'
    """

    params = []

    if sport_id:
        sql += " AND p.sport_id = ?"
        params.append(sport_id)

    sql += " ORDER BY p.scheduled_at"

    with get_connection() as conn:
        return [
            dict(r)
            for r in conn.execute(sql, params)
        ]


def join_partner_post(
    post_id,
    user_id,
    acting_user_id=None
):

    if acting_user_id is None:
        raise PermissionError("Authenticated user required.")

    if acting_user_id != user_id:
        raise PermissionError(
            "You can only join posts using your own account."
        )

    require_existing_user(acting_user_id)

    with get_connection() as conn:

        post = conn.execute("""
            SELECT requester_id, status
            FROM partner_posts
            WHERE post_id = ?
        """, (post_id,)).fetchone()

        if not post or post["status"] != "open":
            raise ValueError(
                "This post is no longer open."
            )

        if post["requester_id"] == user_id:
            raise ValueError(
                "You can't join your own post."
            )

        try:
            conn.execute("""
                INSERT INTO partner_responses
                (post_id, user_id)
                VALUES (?, ?)
            """, (post_id, user_id))

        except sqlite3.IntegrityError:
            raise ValueError(
                "You already asked to join this post."
            )

    log_event(
        "partner_join_requested",
        user_id,
        "partner_post",
        post_id,
    )


def respond_to_join(
    response_id,
    accept: bool,
    owner_id,
    acting_user_id=None
):

    if acting_user_id is None:
        raise PermissionError("Authenticated user required.")

    if acting_user_id != owner_id:
        raise PermissionError(
            "You can only manage your own posts."
        )

    require_existing_user(acting_user_id)

    if not isinstance(accept, bool):
        raise ValueError(  # noqa: TRY004
            "Response must be True or False."
        )

    with get_connection() as conn:

        resp = conn.execute("""
            SELECT
                r.post_id,
                p.requester_id,
                p.slots_needed
            FROM partner_responses r
            JOIN partner_posts p
                ON p.post_id = r.post_id
            WHERE r.response_id = ?
        """, (response_id,)).fetchone()

        if not resp:
            raise ValueError("Join request not found.")

        if resp["requester_id"] != owner_id:
            raise PermissionError(
                "Only the post owner can respond."
            )

        new_status = (
            "accepted" if accept else "declined"
        )

        conn.execute("""
            UPDATE partner_responses
            SET status = ?
            WHERE response_id = ?
        """, (new_status, response_id))

        accepted = conn.execute("""
            SELECT COUNT(*)
            FROM partner_responses
            WHERE post_id = ?
            AND status = 'accepted'
        """, (resp["post_id"],)).fetchone()[0]

        if accepted >= resp["slots_needed"]:
            conn.execute("""
                UPDATE partner_posts
                SET status = 'full'
                WHERE post_id = ?
            """, (resp["post_id"],))

    log_event(
        f"partner_join_{new_status}",
        acting_user_id,
        "partner_post",
        resp["post_id"],
    )


# =====================================================
# USER PROFILE
# =====================================================

def save_user_profile(
    user_id,
    full_name,
    municipality,
    bio,
    sports,
    skill_level,
    acting_user_id=None
):

    if not user_id:
        raise ValueError(
            "A valid user ID is required."
        )

    if acting_user_id is None:
        raise PermissionError("Authenticated user required.")

    if acting_user_id != user_id:
        raise PermissionError(
            "You can only update your own profile."
        )

    if not full_name or not full_name.strip():
        raise ValueError("Full name is required.")

    skill_level = (skill_level or "").strip().lower()

    allowed_skills = (
        "beginner",
        "intermediate",
        "advanced"
    )

    if skill_level not in allowed_skills:
        raise ValueError("Invalid skill level.")

    cleaned_sports = []

    for sport in sports or []:

        sport_name = str(sport).strip()

        if (
            sport_name
            and sport_name.lower() not in [
                s.lower() for s in cleaned_sports
            ]
        ):
            cleaned_sports.append(sport_name)

    conn = get_connection()

    try:

        encrypted_bio = encrypt_data(
            bio.strip() if bio else None
        )

        cursor = conn.execute("""
            UPDATE users
            SET
                full_name = ?,
                municipality = ?,
                bio = ?
            WHERE user_id = ?
        """, (
            full_name.strip(),
            municipality.strip() if municipality else None,
            encrypted_bio,
            user_id,
        ))

        if cursor.rowcount == 0:
            raise ValueError(
                "User account was not found."
            )

        conn.execute(
            "DELETE FROM sports_preferences WHERE user_id = ?",
            (user_id,),
        )

        for sport_name in cleaned_sports:

            conn.execute(
                "INSERT OR IGNORE INTO sports (name) VALUES (?)",
                (sport_name,),
            )

            sport = conn.execute(
                "SELECT sport_id FROM sports WHERE name = ?",
                (sport_name,),
            ).fetchone()

            if sport:
                conn.execute("""
                    INSERT INTO sports_preferences
                    (user_id, sport_id, skill_level)
                    VALUES (?, ?, ?)
                """, (
                    user_id,
                    sport["sport_id"],
                    skill_level,
                ))

        conn.commit()
        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def list_partner_profiles(current_user_id=None):

    require_existing_user(current_user_id)

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT
                users.user_id,
                users.full_name AS name,
                users.municipality AS location,
                users.bio,
                sports.name AS sport,
                sports_preferences.skill_level AS skill
            FROM users
            LEFT JOIN sports_preferences
                ON users.user_id = sports_preferences.user_id
            LEFT JOIN sports
                ON sports_preferences.sport_id = sports.sport_id
            WHERE users.role = 'user'
            ORDER BY users.full_name, sports.name
        """).fetchall()

        profiles = [dict(row) for row in rows]

    for profile in profiles:
        profile["bio"] = decrypt_data(profile["bio"])

    return profiles


# =====================================================
# DASHBOARD
# =====================================================

def get_dashboard_stats():

    with get_connection() as conn:

        one = lambda q: conn.execute(q).fetchone()[0]

        return {
            "total_users": one(
                "SELECT COUNT(*) FROM users"
            ),
            "approved_venues": one(
                "SELECT COUNT(*) FROM venues WHERE status = 'approved'"
            ),
            "open_posts": one(
                "SELECT COUNT(*) FROM partner_posts WHERE status = 'open'"
            ),
            "total_reviews": one(
                "SELECT COUNT(*) FROM venue_recommendations"
            ),
        }


# =====================================================
# ADMIN-ASSISTED PASSWORD RECOVERY
# =====================================================

def request_password_reset(email):

    email = (email or "").strip().lower()

    if not email:
        return False

    with get_connection() as conn:

        conn.execute("""
            UPDATE password_reset_requests
            SET
                status = 'expired',
                token_hash = NULL
            WHERE status = 'approved'
            AND expires_at <= datetime('now')
        """)

        user = conn.execute(
            """
            SELECT user_id
            FROM users
            WHERE LOWER(email) = ?
            """,
            (email,),
        ).fetchone()

        if user is None:
            return False

        try:
            conn.execute("""
                INSERT INTO password_reset_requests (user_id)
                VALUES (?)
            """, (user["user_id"],))

        except sqlite3.IntegrityError:
            return False

        user_id = user["user_id"]

    log_event(
        "password_reset_requested",
        user_id,
        "password_reset",
        user_id,
    )

    return True


def list_password_reset_requests(admin_id):

    require_admin_user(admin_id)

    with get_connection() as conn:
        return [
            dict(row)
            for row in conn.execute("""
                SELECT
                    r.reset_id,
                    r.user_id,
                    u.username,
                    u.email,
                    u.full_name,
                    r.status,
                    r.requested_at,
                    r.reviewed_at,
                    r.expires_at
                FROM password_reset_requests r
                JOIN users u ON u.user_id = r.user_id
                ORDER BY
                    CASE WHEN r.status = 'pending'
                        THEN 0 ELSE 1 END,
                    r.requested_at DESC
            """)
        ]


def approve_password_reset(
    reset_id,
    admin_id,
    expiry_minutes=15
):

    require_admin_user(admin_id)

    if (
        not isinstance(expiry_minutes, int)
        or isinstance(expiry_minutes, bool)
        or not 5 <= expiry_minutes <= 1440
    ):
        raise ValueError(
            "Expiry must be between 5 and 1440 minutes."
        )

    token = secrets.token_urlsafe(32)

    token_hash = hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()

    with get_connection() as conn:

        result = conn.execute("""
            UPDATE password_reset_requests
            SET
                token_hash = ?,
                status = 'approved',
                reviewed_by = ?,
                reviewed_at = datetime('now'),
                expires_at = datetime('now', ?)
            WHERE reset_id = ?
            AND status = 'pending'
        """, (
            token_hash,
            admin_id,
            f"+{expiry_minutes} minutes",
            reset_id,
        ))

        if result.rowcount != 1:
            raise ValueError(
                "Request not found or it is no longer pending."
            )

        user_id = conn.execute(
            "SELECT user_id FROM password_reset_requests WHERE reset_id = ?",
            (reset_id,),
        ).fetchone()["user_id"]

        _insert_audit_event(
            conn,
            admin_id,
            "password_reset_approved",
            "password_reset",
            reset_id,
            f"Approved recovery request for user ID {user_id}.",
        )

    return token


def reject_password_reset(reset_id, admin_id):

    require_admin_user(admin_id)

    with get_connection() as conn:

        result = conn.execute("""
            UPDATE password_reset_requests
            SET
                status = 'rejected',
                reviewed_by = ?,
                reviewed_at = datetime('now'),
                token_hash = NULL
            WHERE reset_id = ?
            AND status = 'pending'
        """, (admin_id, reset_id))

        if result.rowcount != 1:
            raise ValueError(
                "Request not found or it is no longer pending."
            )


    log_event(
        "password_reset_rejected",
        admin_id,
        "password_reset",
        reset_id,
    )


def complete_password_reset(token, new_password):

    if not new_password or len(new_password) < 8:
        raise ValueError(
            "Password must be at least 8 characters."
        )

    token = (token or "").strip()

    if not token:
        return False

    token_hash = hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()

    password_hash = _hash_password(new_password)

    with get_connection() as conn:

        request = conn.execute("""
            SELECT reset_id, user_id
            FROM password_reset_requests
            WHERE token_hash = ?
            AND status = 'approved'
            AND expires_at > datetime('now')
        """, (token_hash,)).fetchone()

        if request is None:
            return False

        conn.execute("""
            UPDATE users
            SET password_hash = ?
            WHERE user_id = ?
        """, (
            password_hash,
            request["user_id"],
        ))

        conn.execute("""
            UPDATE password_reset_requests
            SET
                status = 'used',
                token_hash = NULL,
                used_at = datetime('now')
            WHERE reset_id = ?
        """, (request["reset_id"],))

        _insert_audit_event(
            conn,
            request["user_id"],
            "password_reset_completed",
            "user",
            request["user_id"],
            "Password successfully reset using an approved recovery code.",
        )

    return True


# =====================================================
# CONNECTION REQUESTS
# =====================================================

def create_connection_request(
    authenticated_sender_id,
    receiver_id
):
    """Create a connection request between two users."""

    if authenticated_sender_id is None:
        raise PermissionError("Authenticated user required.")

    if receiver_id is None:
        raise ValueError("Receiver ID is required.")

    if authenticated_sender_id == receiver_id:
        raise ValueError(
            "You cannot send a connection request to yourself."
        )

    require_existing_user(authenticated_sender_id)
    require_existing_user(receiver_id)

    with get_connection() as conn:

        # Prevent duplicate pending requests.
        existing = conn.execute("""
            SELECT request_id
            FROM connection_requests
            WHERE sender_id = ?
            AND receiver_id = ?
            AND status = 'pending'
        """, (
            authenticated_sender_id,
            receiver_id,
        )).fetchone()

        if existing:
            raise ValueError(
                "You already sent a pending request to this player."
            )

        # Prevent duplicate reverse pending requests.
        reverse_pending = conn.execute("""
            SELECT request_id
            FROM connection_requests
            WHERE sender_id = ?
            AND receiver_id = ?
            AND status = 'pending'
        """, (
            receiver_id,
            authenticated_sender_id,
        )).fetchone()

        if reverse_pending:
            raise ValueError(
                "This player has already sent you a pending request."
            )

        # Check existing accepted connections.
        accepted = conn.execute("""
            SELECT request_id
            FROM connection_requests
            WHERE status = 'accepted'
            AND (
                (sender_id = ? AND receiver_id = ?)
                OR
                (sender_id = ? AND receiver_id = ?)
            )
        """, (
            authenticated_sender_id,
            receiver_id,
            receiver_id,
            authenticated_sender_id,
        )).fetchone()

        if accepted:
            raise ValueError(
                "You are already connected with this player."
            )

        cursor = conn.execute("""
            INSERT INTO connection_requests (
                sender_id,
                receiver_id,
                status,
                is_read,
                sender_is_read
            )
            VALUES (?, ?, 'pending', 0, 0)
        """, (
            authenticated_sender_id,
            receiver_id,
        ))

        conn.commit()

        return cursor.lastrowid


def list_received_connection_requests(authenticated_user_id):
    """List connection requests received by a user."""

    if authenticated_user_id is None:
        raise PermissionError("Authenticated user required.")

    require_existing_user(authenticated_user_id)

    with get_connection() as conn:

        requests = conn.execute("""
            SELECT
                cr.request_id,
                cr.sender_id,
                cr.receiver_id,
                cr.status,
                cr.created_at,
                cr.is_read,
                u.full_name,
                u.email
            FROM connection_requests cr
            JOIN users u
                ON cr.sender_id = u.user_id
            WHERE cr.receiver_id = ?
            ORDER BY cr.created_at DESC
        """, (authenticated_user_id,)).fetchall()

    return [
        dict(request)
        for request in requests
    ]


def respond_to_connection_request(
    authenticated_receiver_id,
    request_id,
    decision
):
    """
    Accept or decline an incoming connection request.

    The sender receives an unread notification.
    """

    if authenticated_receiver_id is None:
        raise PermissionError("Authenticated user required.")

    if request_id is None:
        raise ValueError("Request ID is required.")

    if decision not in ("accepted", "declined"):
        raise ValueError("Invalid decision.")

    require_existing_user(authenticated_receiver_id)

    conn = get_connection()

    try:

        conn.execute("BEGIN IMMEDIATE")

        request = conn.execute("""
            SELECT
                request_id,
                sender_id,
                receiver_id,
                status
            FROM connection_requests
            WHERE request_id = ?
        """, (request_id,)).fetchone()

        if request is None:
            raise ValueError(
                "Connection request not found."
            )

        if request["receiver_id"] != authenticated_receiver_id:
            raise PermissionError(
                "You cannot respond to another user's request."
            )

        if request["status"] != "pending":
            raise ValueError(
                "This connection request has already been answered."
            )

        cursor = conn.execute("""
            UPDATE connection_requests
            SET
                status = ?,
                is_read = 1,
                sender_is_read = 0
            WHERE request_id = ?
            AND receiver_id = ?
            AND status = 'pending'
        """, (
            decision,
            request_id,
            authenticated_receiver_id,
        ))

        if cursor.rowcount != 1:
            raise ValueError(
                "Unable to update connection request."
            )

        conn.commit()

        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def mark_connection_requests_read(authenticated_user_id):
    """Mark incoming connection requests as read."""

    if authenticated_user_id is None:
        raise PermissionError("Authenticated user required.")

    require_existing_user(authenticated_user_id)

    with get_connection() as conn:

        cursor = conn.execute("""
            UPDATE connection_requests
            SET is_read = 1
            WHERE receiver_id = ?
            AND is_read = 0
        """, (authenticated_user_id,))

        return cursor.rowcount


# =====================================================
# SENDER NOTIFICATIONS
# =====================================================

def list_sent_connection_updates(authenticated_user_id):
    """
    List accepted or declined requests sent by the current user.

    These are notifications for the original sender.
    """

    if authenticated_user_id is None:
        raise PermissionError("Authenticated user required.")

    require_existing_user(authenticated_user_id)

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT
                cr.request_id,
                cr.sender_id,
                cr.receiver_id,
                cr.status,
                cr.created_at,
                cr.sender_is_read,
                u.full_name AS receiver_name
            FROM connection_requests cr
            JOIN users u
                ON u.user_id = cr.receiver_id
            WHERE cr.sender_id = ?
            AND cr.status IN ('accepted', 'declined')
            ORDER BY cr.created_at DESC
        """, (authenticated_user_id,)).fetchall()

    return [
        dict(row)
        for row in rows
    ]


def mark_sent_connection_updates_read(authenticated_user_id):
    """Mark accepted/declined notifications as read by the sender."""

    if authenticated_user_id is None:
        raise PermissionError("Authenticated user required.")

    require_existing_user(authenticated_user_id)

    with get_connection() as conn:

        cursor = conn.execute("""
            UPDATE connection_requests
            SET sender_is_read = 1
            WHERE sender_id = ?
            AND status IN ('accepted', 'declined')
            AND sender_is_read = 0
        """, (authenticated_user_id,))

        return cursor.rowcount


def get_connection_notification_count(authenticated_user_id):
    """Count unread incoming and outgoing connection notifications."""

    if authenticated_user_id is None:
        raise PermissionError("Authenticated user required.")

    require_existing_user(authenticated_user_id)

    with get_connection() as conn:

        received = conn.execute("""
            SELECT COUNT(*)
            FROM connection_requests
            WHERE receiver_id = ?
            AND status = 'pending'
            AND is_read = 0
        """, (authenticated_user_id,)).fetchone()[0]

        sent = conn.execute("""
            SELECT COUNT(*)
            FROM connection_requests
            WHERE sender_id = ?
            AND status IN ('accepted', 'declined')
            AND sender_is_read = 0
        """, (authenticated_user_id,)).fetchone()[0]

    return received + sent


def get_dashboard_data():
    """
    Retrieve all database information needed by the dashboard.

    Uses existing functions without changing their behavior.
    """
    return {
        "stats": get_dashboard_stats(),
        "posts": list_open_posts(),
        "venues": list_venues(),
        "sports_events": list_published_sports_events(),
    }


# =====================================================
# RUN DATABASE SETUP
# =====================================================

if __name__ == "__main__":
    init_db()

    print("Database ready at:", DB_PATH)
    print("Stats:", get_dashboard_stats())








