import database


def create_admin(tmp_path, monkeypatch):
    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test_audit_integrity.db",
    )
    database.init_db()

    admin_id = database.register_user(
        "integrityadmin",
        "integrity@example.com",
        "password123",
        "Integrity Admin",
    )

    with database.get_connection() as conn:
        conn.execute(
            "UPDATE users SET role = 'admin' WHERE user_id = ?",
            (admin_id,),
        )

    return admin_id


def test_new_audit_event_is_verified(tmp_path, monkeypatch):
    admin_id = create_admin(tmp_path, monkeypatch)

    database.log_event(
        "integrity_test",
        user_id=admin_id,
        entity_type="user",
        entity_id=admin_id,
        details="Original details",
    )

    records = database.get_audit_records(admin_id)

    event = next(
        record for record in records
        if record["action"] == "integrity_test"
    )

    assert event["integrity_hash"]
    assert event["integrity_status"] == "verified"


def test_modified_audit_event_is_detected(tmp_path, monkeypatch):
    admin_id = create_admin(tmp_path, monkeypatch)

    database.log_event(
        "integrity_test",
        user_id=admin_id,
        entity_type="user",
        entity_id=admin_id,
        details="Original details",
    )

    with database.get_connection() as conn:
        conn.execute(
            """
            UPDATE audit_events
            SET details = ?
            WHERE action = ?
            """,
            ("Modified details", "integrity_test"),
        )

    records = database.get_audit_records(admin_id)

    event = next(
        record for record in records
        if record["action"] == "integrity_test"
    )

    assert event["integrity_status"] == "tampered"


def test_legacy_audit_event_is_unverified(tmp_path, monkeypatch):
    admin_id = create_admin(tmp_path, monkeypatch)

    with database.get_connection() as conn:
        conn.execute(
            """
            INSERT INTO audit_events (
                user_id, action, entity_type, entity_id, details
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                admin_id,
                "legacy_test",
                "user",
                admin_id,
                "Legacy record without signature",
            ),
        )

    records = database.get_audit_records(admin_id)

    event = next(
        record for record in records
        if record["action"] == "legacy_test"
    )

    assert event["integrity_hash"] is None
    assert event["integrity_status"] == "legacy_unverified"
