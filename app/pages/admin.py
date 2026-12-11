
import flet as ft

from app import theme
from app.auth import require_current_admin
from database import (
    list_users,
    get_audit_records,
    list_password_reset_requests,
    approve_password_reset,
    reject_password_reset,
    set_user_active,
    set_user_role,
    list_venues,
    delete_venue,
)


def build(page):
    """Build the administrator dashboard."""

    require_current_admin(page)

    colors = theme.get_colors()

    content = ft.Column(
        spacing=15,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    user_search = ft.TextField(
        label="Search users",
        hint_text="Name, username, or email",
        prefix_icon=ft.Icons.SEARCH,
        width=340,
        on_change=lambda e: refresh(),
    )

    role_filter = ft.Dropdown(
        label="Role",
        value="All",
        options=[
            ft.dropdown.Option("All"),
            ft.dropdown.Option("admin"),
            ft.dropdown.Option("user"),
            ft.dropdown.Option("auditor"),
            ft.dropdown.Option("sports_organizer"),
        ],
        width=180,
        on_select=lambda e: refresh(),
    )

    status_filter = ft.Dropdown(
        label="Account Status",
        value="All",
        options=[
            ft.dropdown.Option("All"),
            ft.dropdown.Option("Active"),
            ft.dropdown.Option("Inactive"),
        ],
        width=200,
        on_select=lambda e: refresh(),
    )

    audit_search = ft.TextField(
        label="Search audit history",
        hint_text="Action, actor, account, or details",
        prefix_icon=ft.Icons.SEARCH,
        width=340,
        on_change=lambda e: refresh(),
    )

    audit_filter = ft.Dropdown(
        label="Event Type",
        value="All",
        options=[ft.dropdown.Option("All")],
        width=220,
        on_select=lambda e: refresh(),
    )

    def show_message(title, message):
        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text(title),
                content=ft.Text(message),
                actions=[
                    ft.TextButton(
                        "OK",
                        on_click=lambda e: page.pop_dialog(),
                    )
                ],
            )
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
                    size=12,
                    color=colors["MUTED"],
                )
            )

        return ft.Column(
            controls=controls,
            spacing=4,
        )

    def make_card(controls):
        return ft.Container(
            padding=15,
            bgcolor=colors["CARD"],
            border=ft.Border.all(1, colors["BORDER"]),
            border_radius=12,
            content=ft.Column(
                controls=controls,
                spacing=8,
            ),
        )

    # ==================================================
    # USER MANAGEMENT ACTIONS
    # ==================================================

    def confirm_user_status(user_id, username, activate):
        action = "activate" if activate else "deactivate"

        def apply_change(e):
            page.pop_dialog()
            try:
                require_current_admin(page)
                set_user_active(
                    user_id,
                    activate,
                    page.data["user"]["user_id"],
                )
                refresh()
                show_message(
                    "Account Updated",
                    f"{username} has been {action}d successfully.",
                )
            except (ValueError, PermissionError) as ex:
                show_message("Unable to Update Account", str(ex))
                refresh()

        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Confirm Account Status Change"),
                content=ft.Text(
                    f"Are you sure you want to {action} the account "
                    f"'{username}'?"
                ),
                actions=[
                    ft.TextButton(
                        "Cancel",
                        on_click=lambda e: page.pop_dialog(),
                    ),
                    ft.TextButton(
                        "Confirm",
                        on_click=apply_change,
                    ),
                ],
            )
        )

    def confirm_user_role(user_id, username, new_role):
        if new_role == "admin":
            action = "promote"
        elif new_role == "user":
            action = "demote"
        else:
            action = "assign"

        role_label = new_role.replace("_", " ")

        def apply_change(e):
            page.pop_dialog()
            try:
                require_current_admin(page)
                set_user_role(
                    user_id,
                    new_role,
                    page.data["user"]["user_id"],
                )
                refresh()
                show_message(
                    "Role Updated",
                    f"{username} has been assigned the {role_label} role.",
                )
            except (ValueError, PermissionError) as ex:
                show_message("Unable to Update Role", str(ex))
                refresh()

        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Confirm Role Change"),
                content=ft.Text(
                    f"Are you sure you want to {action} "
                    f"'{username}' to {role_label}?"
                ),
                actions=[
                    ft.TextButton(
                        "Cancel",
                        on_click=lambda e: page.pop_dialog(),
                    ),
                    ft.TextButton(
                        "Confirm",
                        on_click=apply_change,
                    ),
                ],
            )
        )

    # ==================================================
    # VENUE MANAGEMENT
    # ==================================================

    def confirm_venue_delete(venue_id, venue_name):

        def apply_delete(e):
            page.pop_dialog()

            try:
                require_current_admin(page)

                delete_venue(
                    venue_id,
                    page.data["user"]["user_id"],
                )

                refresh()

                show_message(
                    "Venue Deleted",
                    f'"{venue_name}" has been permanently deleted.',
                )

            except (ValueError, PermissionError) as ex:
                show_message(
                    "Unable to Delete Venue",
                    str(ex),
                )
                refresh()

            except Exception:
                show_message(
                    "Deletion Failed",
                    "An unexpected error occurred. Please try again.",
                )
                refresh()

        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Confirm Venue Deletion"),
                content=ft.Text(
                    f'Are you sure you want to permanently delete '
                    f'"{venue_name}"?\n\n'
                    "This action cannot be undone. "
                    "Its associated reviews, sports, and pending edits "
                    "will also be deleted."
                ),
                actions=[
                    ft.TextButton(
                        "Cancel",
                        on_click=lambda e: page.pop_dialog(),
                    ),
                    ft.TextButton(
                        "Delete Venue",
                        on_click=apply_delete,
                    ),
                ],
            )
        )

    # ==================================================
    # REFRESH ADMIN DASHBOARD
    # ==================================================

    selected_audit_account = {"user_id": None}

    def open_audit_account(user_id):
        selected_audit_account["user_id"] = user_id
        refresh()

    def back_to_audit_accounts(e=None):
        selected_audit_account["user_id"] = None
        refresh()

    def refresh():
        try:
            require_current_admin(page)

            admin_id = page.data["user"]["user_id"]

            users = list_users(admin_id)

            requests = list_password_reset_requests(
                admin_id
            )

            records = get_audit_records(
                admin_id,
                limit=None,
            )

            # Get all venue statuses for administration.
            approved_venues = list_venues(
                status="approved",
                admin_id=admin_id,
            )

            pending_venues = list_venues(
                status="pending",
                admin_id=admin_id,
            )

            rejected_venues = list_venues(
                status="rejected",
                admin_id=admin_id,
            )

            venues = (
                approved_venues
                + pending_venues
                + rejected_venues
            )

            pending_count = sum(
                1 for item in requests
                if item["status"] == "pending"
            )

            active_count = sum(
                1 for user in users if user["is_active"]
            )

            inactive_count = len(users) - active_count

            admin_count = sum(
                1 for user in users if user["role"] == "admin"
            )

            auditor_count = sum(
                1 for user in users if user["role"] == "auditor"
            )

            sports_organizer_count = sum(
                1 for user in users
                if user["role"] == "sports_organizer"
            )

            # ==================================================
            # HEADER AND STATISTICS
            # ==================================================

            content.controls = [
                section_title(
                    "Admin Panel",
                    "Manage accounts, venues, password recovery, and system activity.",
                ),

                section_title(
                    "Dashboard Statistics",
                    "Overview of registered accounts and recovery requests.",
                ),

                ft.Row(
                    controls=[
                        ft.Container(
                            width=180,
                            content=make_card([
                                ft.Text("Total Users", color=colors["MUTED"]),
                                ft.Text(
                                    str(len(users)),
                                    size=26,
                                    weight=ft.FontWeight.BOLD,
                                    color=colors["GREEN"],
                                ),
                            ]),
                        ),
                        ft.Container(
                            width=180,
                            content=make_card([
                                ft.Text("Active Users", color=colors["MUTED"]),
                                ft.Text(
                                    str(active_count),
                                    size=26,
                                    weight=ft.FontWeight.BOLD,
                                    color=colors["GREEN"],
                                ),
                            ]),
                        ),
                        ft.Container(
                            width=180,
                            content=make_card([
                                ft.Text("Inactive Users", color=colors["MUTED"]),
                                ft.Text(
                                    str(inactive_count),
                                    size=26,
                                    weight=ft.FontWeight.BOLD,
                                    color=colors["WHITE"],
                                ),
                            ]),
                        ),
                        ft.Container(
                            width=180,
                            content=make_card([
                                ft.Text("Administrators", color=colors["MUTED"]),
                                ft.Text(
                                    str(admin_count),
                                    size=26,
                                    weight=ft.FontWeight.BOLD,
                                    color=colors["GREEN"],
                                ),
                            ]),
                        ),
                        ft.Container(
                            width=180,
                            content=make_card([
                                ft.Text("Auditors", color=colors["MUTED"]),
                                ft.Text(
                                    str(auditor_count),
                                    size=26,
                                    weight=ft.FontWeight.BOLD,
                                    color=colors["GREEN"],
                                ),
                            ]),
                        ),
                        ft.Container(
                            width=180,
                            content=make_card([
                                ft.Text("Sports Organizers", color=colors["MUTED"]),
                                ft.Text(
                                    str(sports_organizer_count),
                                    size=26,
                                    weight=ft.FontWeight.BOLD,
                                    color=colors["GREEN"],
                                ),
                            ]),
                        ),
                        ft.Container(
                            width=180,
                            content=make_card([
                                ft.Text("Pending Recovery", color=colors["MUTED"]),
                                ft.Text(
                                    str(pending_count),
                                    size=26,
                                    weight=ft.FontWeight.BOLD,
                                    color=colors["GREEN"],
                                ),
                            ]),
                        ),
                    ],
                    wrap=True,
                    spacing=10,
                ),
            ]

            # ==================================================
            # VENUE MANAGEMENT
            # ==================================================

            content.controls.extend([
                section_title(
                    "Venue Management",
                    "View and permanently remove venues from KawatCamSur.",
                ),
                ft.Text(
                    f"Total venues: {len(venues)}",
                    color=colors["MUTED"],
                    size=12,
                ),
            ])

            if venues:

                venue_cards = []

                for venue in venues:

                    venue_name = venue.get("name") or "Unnamed Venue"

                    venue_status = (
                        venue.get("status") or "unknown"
                    ).upper()

                    venue_location = (
                        venue.get("municipality")
                        or "Location not specified"
                    )

                    venue_sports = (
                        venue.get("sports")
                        or "No sports specified"
                    )

                    venue_address = (
                        venue.get("address")
                        or "No address provided"
                    )

                    venue_cards.append(
                        ft.Container(
                            col={"sm": 12, "md": 6, "lg": 4},
                            content=make_card([
                            ft.Text(
                                venue_name,
                                weight=ft.FontWeight.BOLD,
                                color=colors["WHITE"],
                                size=16,
                            ),
                            ft.Text(
                                f"Municipality: {venue_location}",
                                color=colors["MUTED"],
                            ),
                            ft.Text(
                                f"Address: {venue_address}",
                                color=colors["MUTED"],
                            ),
                            ft.Text(
                                f"Sports: {venue_sports}",
                                color=colors["MUTED"],
                            ),
                            ft.Text(
                                f"Status: {venue_status}",
                                color=colors["GREEN"],
                                weight=ft.FontWeight.BOLD,
                            ),
                            ft.Row(
                                controls=[
                                    ft.Button(
                                        "Delete Venue",
                                        icon=ft.Icons.DELETE_OUTLINE,
                                        on_click=lambda e,
                                            vid=venue["venue_id"],
                                            vname=venue_name:
                                                confirm_venue_delete(
                                                    vid,
                                                    vname,
                                                ),
                                    ),
                                ],
                                spacing=10,
                            ),
                        ]),
                        ),
                    )

                content.controls.append(
                    ft.ResponsiveRow(
                        controls=venue_cards,
                        spacing=12,
                        run_spacing=12,
                    )
                )

            else:
                content.controls.append(
                    ft.Text(
                        "No venues found.",
                        color=colors["MUTED"],
                    )
                )

            # ==================================================
            # USER MANAGEMENT
            # ==================================================

            content.controls.append(
                section_title(
                    "User Management",
                    "Registered accounts in KawatCamSur.",
                )
            )

            content.controls.append(
                ft.Row(
                    controls=[
                        user_search,
                        role_filter,
                        status_filter,
                    ],
                    wrap=True,
                    spacing=10,
                )
            )

            def reset_user_filters(e):
                user_search.value = ""
                role_filter.value = "All"
                status_filter.value = "All"
                refresh()

            content.controls.append(
                ft.TextButton(
                    "Reset Filters",
                    on_click=reset_user_filters,
                )
            )

            search_term = (
                user_search.value or ""
            ).strip().casefold()

            selected_role = role_filter.value or "All"

            selected_status = status_filter.value or "All"

            filtered_users = [
                user for user in users
                if (
                    not search_term
                    or search_term in (user["full_name"] or "").casefold()
                    or search_term in (user["username"] or "").casefold()
                    or search_term in (user["email"] or "").casefold()
                )
                and (
                    selected_role == "All"
                    or user["role"] == selected_role
                )
                and (
                    selected_status == "All"
                    or (
                        selected_status == "Active"
                        and bool(user["is_active"])
                    )
                    or (
                        selected_status == "Inactive"
                        and not bool(user["is_active"])
                    )
                )
            ]

            content.controls.append(
                ft.Text(
                    f"Showing {len(filtered_users)} of {len(users)} users",
                    color=colors["MUTED"],
                    size=12,
                )
            )

            if filtered_users:

                user_cards = []

                for user in filtered_users:

                    user_cards.append(
                        ft.Container(
                            col={"sm": 12, "md": 6, "lg": 4},
                            content=make_card([
                            ft.Text(
                                user["full_name"],
                                weight=ft.FontWeight.BOLD,
                                color=colors["WHITE"],
                            ),
                            ft.Text(
                                f"Username: {user['username']}",
                                color=colors["MUTED"],
                            ),
                            ft.Text(
                                f"Email: {user['email']}",
                                color=colors["MUTED"],
                            ),
                            ft.Text(
                                f"Role: {user['role'].replace('_', ' ').title()}",
                                color=colors["GREEN"],
                            ),
                            ft.Text(
                                "Account Status: "
                                + (
                                    "ACTIVE"
                                    if user["is_active"]
                                    else "INACTIVE"
                                ),
                                color=(
                                    colors["GREEN"]
                                    if user["is_active"]
                                    else colors["MUTED"]
                                ),
                                weight=ft.FontWeight.BOLD,
                            ),
                            ft.Button(
                                "Deactivate" if user["is_active"] else "Activate",
                                on_click=lambda e,
                                    uid=user["user_id"],
                                    uname=user["username"],
                                    activate=not bool(user["is_active"]):
                                        confirm_user_status(
                                            uid,
                                            uname,
                                            activate,
                                        ),
                            ),
                            ft.Dropdown(
                                label="Assign Role",
                                value=user["role"],
                                options=[
                                    ft.dropdown.Option("user", "User"),
                                    ft.dropdown.Option("admin", "Admin"),
                                    ft.dropdown.Option("auditor", "Auditor"),
                                    ft.dropdown.Option(
                                        "sports_organizer",
                                        "Sports Organizer",
                                    ),
                                ],
                                disabled=(
                                    user["user_id"]
                                    == page.data["user"]["user_id"]
                                ),
                                on_select=lambda e,
                                    uid=user["user_id"],
                                    uname=user["username"]:
                                        confirm_user_role(
                                            uid,
                                            uname,
                                            e.control.value,
                                        ),
                            ),
                        ]),
                        ),
                    )

                content.controls.append(
                    ft.ResponsiveRow(
                        controls=user_cards,
                        spacing=12,
                        run_spacing=12,
                    )
                )

            elif users:
                content.controls.append(
                    ft.Text(
                        "No users match your search or filters."
                    )
                )

            else:
                content.controls.append(
                    ft.Text("No registered users found.")
                )

            # ==================================================
            # PASSWORD RECOVERY
            # ==================================================

            content.controls.extend([
                section_title(
                    "Password Recovery Requests",
                    "Approve or reject requests submitted by users.",
                )
            ])

            if requests:

                request_cards = []

                for request in requests:

                    controls = [
                        ft.Text(
                            request["full_name"],
                            weight=ft.FontWeight.BOLD,
                            color=colors["WHITE"],
                        ),
                        ft.Text(
                            f"Email: {request['email']}",
                            color=colors["MUTED"],
                        ),
                        ft.Text(
                            f"Status: {request['status'].upper()}",
                            color=colors["GREEN"],
                        ),
                        ft.Text(
                            f"Requested: {request['requested_at']}",
                            color=colors["MUTED"],
                            size=11,
                        ),
                    ]

                    if request["status"] == "pending":

                        async def copy_recovery_code(code):
                            await ft.Clipboard().set(code)

                            page.show_dialog(
                                ft.AlertDialog(
                                    title=ft.Text("Copied"),
                                    content=ft.Text(
                                        "Recovery code copied to clipboard."
                                    ),
                                    actions=[
                                        ft.TextButton(
                                            "OK",
                                            on_click=lambda e: page.pop_dialog(),
                                        )
                                    ],
                                )
                            )

                        def approve_handler(
                            e,
                            reset_id=request["reset_id"],
                        ):
                            try:
                                require_current_admin(page)

                                code = approve_password_reset(
                                    reset_id,
                                    page.data["user"]["user_id"],
                                )

                                refresh()

                                page.show_dialog(
                                    ft.AlertDialog(
                                        modal=True,
                                        title=ft.Text(
                                            "Recovery Request Approved"
                                        ),
                                        content=ft.Text(
                                            "Give this one-time recovery code "
                                            "directly to the account owner:\n\n"
                                            f"{code}\n\n"
                                            "This code expires in 15 minutes "
                                            "and can only be used once."
                                        ),
                                        actions=[
                                            ft.TextButton(
                                                "Copy Code",
                                                on_click=lambda e: page.run_task(
                                                    copy_recovery_code,
                                                    code,
                                                ),
                                            ),
                                            ft.TextButton(
                                                "OK",
                                                on_click=lambda e: page.pop_dialog(),
                                            ),
                                        ],
                                    )
                                )

                            except (ValueError, PermissionError) as ex:
                                show_message(
                                    "Unable to Approve",
                                    str(ex),
                                )
                                refresh()

                        def reject_handler(
                            e,
                            reset_id=request["reset_id"],
                        ):
                            try:
                                require_current_admin(page)

                                reject_password_reset(
                                    reset_id,
                                    page.data["user"]["user_id"],
                                )

                                refresh()

                            except (ValueError, PermissionError) as ex:
                                show_message(
                                    "Unable to Reject",
                                    str(ex),
                                )
                                refresh()

                        controls.append(
                            ft.Row(
                                controls=[
                                    ft.Button(
                                        "Approve",
                                        on_click=approve_handler,
                                    ),
                                    ft.OutlinedButton(
                                        "Reject",
                                        on_click=reject_handler,
                                    ),
                                ],
                                spacing=10,
                            )
                        )

                    request_cards.append(
                        ft.Container(
                            col={"sm": 12, "md": 6, "lg": 4},
                            content=make_card(controls),
                        )
                    )

                content.controls.append(
                    ft.ResponsiveRow(
                        controls=request_cards,
                        spacing=12,
                        run_spacing=12,
                    )
                )

            else:
                content.controls.append(
                    ft.Text(
                        "No password recovery requests.",
                        color=colors["MUTED"],
                    )
                )

            # ==================================================
            # AUDIT HISTORY
            actions = sorted({
                record["action"] for record in records
                if record.get("action")
            })

            audit_filter.options = [
                ft.dropdown.Option("All")
            ] + [
                ft.dropdown.Option(action)
                for action in actions
            ]

            if audit_filter.value not in ["All"] + actions:
                audit_filter.value = "All"

            search_term = (audit_search.value or "").strip().casefold()
            selected_action = audit_filter.value or "All"

            selected_user_id = selected_audit_account["user_id"]
            selected_user = next(
                (
                    user for user in users
                    if user["user_id"] == selected_user_id
                ),
                None,
            )

            if selected_user_id is not None and selected_user is None:
                selected_audit_account["user_id"] = None
                selected_user_id = None

            def get_account_records(user):
                account_id = user["user_id"]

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

                account_searchable = " ".join(
                    str(user.get(field) or "")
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

            content.controls.extend([
                section_title(
                    (
                        f"Audit History - {selected_user['full_name']}"
                        if selected_user
                        else "Audit History"
                    ),
                    (
                        "Complete activity history for this account."
                        if selected_user
                        else "Select an account to view its complete activity history."
                    ),
                ),
                ft.Row(
                    controls=[
                        audit_search,
                        audit_filter,
                    ],
                    wrap=True,
                    spacing=10,
                ),
            ])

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
                                    record["action"].replace("_", " ").title(),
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
                                    f"Date: {record['created_at']}",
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
                                    record.get("details") or "No additional details.",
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

                for user in users:
                    account_records, matching_records = get_account_records(user)

                    if not matching_records:
                        continue

                    displayed_events += len(matching_records)

                    account_cards.append(
                        ft.Container(
                            col={"sm": 12, "md": 6, "lg": 4},
                            padding=15,
                            bgcolor=colors["CARD"],
                            border=ft.Border.all(1, colors["BORDER"]),
                            border_radius=12,
                            ink=True,
                            on_click=lambda e, uid=user["user_id"]: (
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
                                        user["full_name"],
                                        weight=ft.FontWeight.BOLD,
                                        color=colors["WHITE"],
                                        size=15,
                                    ),
                                    ft.Text(
                                        f"@{user['username']}",
                                        color=colors["MUTED"],
                                        size=12,
                                    ),
                                    ft.Text(
                                        user.get("email") or "No email provided",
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
                    "Refresh Admin Panel",
                    icon=ft.Icons.REFRESH,
                    on_click=lambda e: refresh(),
                )
            )

            page.update()

        except PermissionError:

            content.controls = [
                ft.Text(
                    "Administrator access required.",
                    color=ft.Colors.RED_400,
                    size=18,
                )
            ]

            page.update()

    refresh()

    return ft.Container(
        expand=True,
        padding=15,
        bgcolor=colors["BG"],
        content=content,
    )
