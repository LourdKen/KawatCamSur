import flet as ft

from app import theme
from app.auth import require_current_permission
from database import (
    get_audit_records_for_auditor,
    list_users_for_auditor,
)


def build(page):
    """Build the read-only, account-grouped Auditor dashboard."""

    user = require_current_permission(page, "view_audit_logs")
    auditor_id = user["user_id"]
    colors = theme.get_colors()

    content = ft.Column(
        spacing=15,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    audit_search = ft.TextField(
        label="Search audit history",
        hint_text="Name, username, email, action, or details",
        prefix_icon=ft.Icons.SEARCH,
        width=340,
    )

    audit_filter = ft.Dropdown(
        label="Event Type",
        value="All",
        options=[ft.dropdown.Option("All")],
        width=220,
    )

    records = []
    users = []
    selected_audit_account = {"user_id": None}

    def make_card(controls):
        return ft.Container(
            padding=15,
            bgcolor=colors["CARD"],
            border=ft.Border.all(1, colors["BORDER"]),
            border_radius=12,
            content=ft.Column(
                controls=controls,
                spacing=7,
            ),
        )

    def section_title(title, subtitle=None):
        controls = [
            ft.Text(
                title,
                size=19,
                weight=ft.FontWeight.BOLD,
                color=colors["WHITE"],
            )
        ]

        if subtitle:
            controls.append(
                ft.Text(
                    subtitle,
                    color=colors["MUTED"],
                )
            )

        return ft.Column(controls=controls, spacing=5)

    def show_message(message):
        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Audit History"),
                content=ft.Text(message),
                actions=[
                    ft.TextButton(
                        "OK",
                        on_click=lambda e: page.pop_dialog(),
                    )
                ],
            )
        )

    def open_audit_account(user_id):
        selected_audit_account["user_id"] = user_id
        refresh()

    def back_to_audit_accounts(e=None):
        selected_audit_account["user_id"] = None
        refresh()

    def get_account_records(account):
        account_id = account["user_id"]

        account_records = [
            record for record in records
            if (
                record.get("user_id") == account_id
                or (
                    record.get("entity_type") == "user"
                    and record.get("entity_id") == account_id
                )
            )
        ]

        matching_records = []

        search_term = (
            (audit_search.value or "").strip().casefold()
        )
        selected_action = audit_filter.value or "All"

        account_searchable = " ".join(
            str(account.get(field) or "")
            for field in ("full_name", "username", "email")
        ).casefold()

        for record in account_records:
            if (
                selected_action != "All"
                and record.get("action") != selected_action
            ):
                continue

            searchable = " ".join(
                str(record.get(field) or "")
                for field in (
                    "action",
                    "entity_type",
                    "entity_id",
                    "details",
                    "actor_username",
                    "actor_email",
                    "target_username",
                    "target_email",
                    "created_at",
                )
            ).casefold()

            if (
                search_term
                and search_term not in searchable
                and search_term not in account_searchable
            ):
                continue

            matching_records.append(record)

        return account_records, matching_records

    def refresh():
        try:
            selected_user_id = selected_audit_account["user_id"]

            selected_user = next(
                (
                    account for account in users
                    if account["user_id"] == selected_user_id
                ),
                None,
            )

            if selected_user_id is not None and selected_user is None:
                selected_audit_account["user_id"] = None
                selected_user_id = None

            actions = sorted({
                record["action"]
                for record in records
                if record.get("action")
            })

            audit_filter.options = [
                ft.dropdown.Option("All"),
                *[
                    ft.dropdown.Option(action)
                    for action in actions
                ],
            ]

            if audit_filter.value not in ["All"] + actions:
                audit_filter.value = "All"

            content.controls = [
                section_title(
                    (
                        f"Audit History - {selected_user['full_name']}"
                        if selected_user
                        else "Audit History"
                    ),
                    (
                        "Complete activity history for this account. "
                        "Records are read-only."
                        if selected_user
                        else "Select an account to view its complete activity history."
                    ),
                ),
                ft.Row(
                    controls=[audit_search, audit_filter],
                    wrap=True,
                    spacing=10,
                ),
            ]

            if selected_user:
                account_records, matching_records = get_account_records(
                    selected_user
                )

                content.controls.append(
                    ft.OutlinedButton(
                        "Back to All Accounts",
                        icon=ft.Icons.ARROW_BACK,
                        on_click=back_to_audit_accounts,
                    )
                )

                content.controls.append(
                    make_card([
                        ft.Text(
                            selected_user["full_name"],
                            size=17,
                            weight=ft.FontWeight.BOLD,
                            color=colors["WHITE"],
                        ),
                        ft.Text(
                            f"Username: @{selected_user['username']}",
                            color=colors["MUTED"],
                        ),
                        ft.Text(
                            f"Email: {selected_user.get('email') or 'Not provided'}",
                            color=colors["MUTED"],
                        ),
                        ft.Text(
                            f"Showing {len(matching_records)} matching events "
                            f"out of {len(account_records)} total events.",
                            color=colors["MUTED"],
                            size=12,
                        ),
                    ])
                )

                if matching_records:
                    for record in matching_records:
                        actor = (
                            record.get("actor_username")
                            or "System / Unknown"
                        )
                        target = record.get("target_username")

                        if record.get("entity_type") == "user":
                            affected = target or (
                                f"User ID {record['entity_id']}"
                                if record.get("entity_id") is not None
                                else "Unknown"
                            )
                        elif record.get("entity_type"):
                            affected = (
                                f"{record['entity_type'].replace('_', ' ').title()} "
                                f"ID {record['entity_id']}"
                                if record.get("entity_id") is not None
                                else record["entity_type"].replace("_", " ").title()
                            )
                        else:
                            affected = "Not specified"

                        content.controls.append(
                            make_card([
                                ft.Text(
                                    record["action"].replace(
                                        "_", " "
                                    ).title(),
                                    weight=ft.FontWeight.BOLD,
                                    color=colors["WHITE"],
                                ),
                                ft.Text(
                                    f"Actor: {actor} "
                                    f"({record.get('actor_email') or 'Unknown'})",
                                    color=colors["MUTED"],
                                    size=12,
                                ),
                                ft.Text(
                                    f"Affected: {affected} "
                                    f"({record.get('target_email') or 'Not applicable'})",
                                    color=colors["MUTED"],
                                    size=12,
                                ),
                                ft.Text(
                                    f"Entity: {record.get('entity_type') or 'None'} "
                                    f"| ID: {record.get('entity_id') or 'None'}",
                                    color=colors["MUTED"],
                                    size=11,
                                ),
                                ft.Text(
                                    f"Date: {record.get('created_at') or 'Unknown'}",
                                    color=colors["MUTED"],
                                    size=11,
                                ),
                                ft.Text(
                                    "Integrity: "
                                    + record.get(
                                        "integrity_status", "unknown"
                                    ).replace("_", " ").title(),
                                    color=colors["MUTED"],
                                    size=11,
                                ),
                                ft.Text(
                                    record.get("details")
                                    or "No additional details.",
                                    color=colors["MUTED"],
                                    size=11,
                                ),
                            ])
                        )
                else:
                    content.controls.append(
                        ft.Text(
                            "No audit events match this account's search or filter.",
                            color=colors["MUTED"],
                        )
                    )

            else:
                account_cards = []
                displayed_events = 0

                for account in users:
                    account_records, matching_records = (
                        get_account_records(account)
                    )

                    if not matching_records:
                        continue

                    displayed_events += len(matching_records)
                    account_id = account["user_id"]

                    account_cards.append(
                        ft.Container(
                            col={"sm": 12, "md": 6, "lg": 4},
                            padding=15,
                            bgcolor=colors["CARD"],
                            border=ft.Border.all(1, colors["BORDER"]),
                            border_radius=12,
                            ink=True,
                            on_click=lambda e, uid=account_id: (
                                open_audit_account(uid)
                            ),
                            content=ft.Column(
                                controls=[
                                    ft.Row(
                                        controls=[
                                            ft.Icon(
                                                ft.Icons.ACCOUNT_CIRCLE,
                                                color=colors["GREEN"],
                                                size=28,
                                            ),
                                            ft.Icon(
                                                ft.Icons.ARROW_FORWARD,
                                                color=colors["MUTED"],
                                                size=18,
                                            ),
                                        ],
                                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                    ),
                                    ft.Text(
                                        account["full_name"],
                                        weight=ft.FontWeight.BOLD,
                                        color=colors["WHITE"],
                                        size=15,
                                    ),
                                    ft.Text(
                                        f"@{account['username']}",
                                        color=colors["MUTED"],
                                        size=12,
                                    ),
                                    ft.Text(
                                        account.get("email") or "No email provided",
                                        color=colors["MUTED"],
                                        size=11,
                                    ),
                                    ft.Text(
                                        f"{len(matching_records)} matching / "
                                        f"{len(account_records)} total events",
                                        color=colors["GREEN"],
                                        weight=ft.FontWeight.BOLD,
                                        size=12,
                                    ),
                                    ft.Text(
                                        "Click to view audit history",
                                        color=colors["MUTED"],
                                        size=11,
                                    ),
                                ],
                                spacing=7,
                            ),
                        )
                    )

                content.controls.append(
                    ft.Text(
                        f"Showing {len(account_cards)} accounts and "
                        f"{displayed_events} matching audit events.",
                        color=colors["MUTED"],
                        size=12,
                    )
                )

                if account_cards:
                    content.controls.append(
                        ft.ResponsiveRow(
                            controls=account_cards,
                            spacing=10,
                            run_spacing=10,
                        )
                    )
                else:
                    content.controls.append(
                        ft.Text(
                            "No audit history matches your search or filter.",
                            color=colors["MUTED"],
                        )
                    )

            content.controls.append(
                ft.OutlinedButton(
                    "Refresh Audit History",
                    icon=ft.Icons.REFRESH,
                    on_click=lambda e: load_records(),
                )
            )

            page.update()

        except PermissionError:
            raise
        except Exception:
            pass  # Keep internal exception details out of terminal output.
            show_message("Unable to display audit history.")

    def load_records():
        nonlocal records, users

        try:
            records = get_audit_records_for_auditor(
                auditor_id,
                limit=None,
            )
            users = list_users_for_auditor(auditor_id)
            refresh()

        except PermissionError:
            raise
        except Exception:
            pass  # Keep internal exception details out of terminal output.
            show_message("Unable to load audit records.")

    audit_search.on_change = lambda e: refresh()
    audit_filter.on_select = lambda e: refresh()

    load_records()

    return ft.Container(
        expand=True,
        padding=15,
        bgcolor=colors["BG"],
        content=content,
    )
