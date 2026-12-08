
import flet as ft

from app import theme
from app.auth import require_current_admin
from database import (
    list_users,
    get_login_records,
    list_password_reset_requests,
    approve_password_reset,
    reject_password_reset,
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

    def refresh():
        try:
            require_current_admin(page)

            users = list_users(page.data["user"]["user_id"])
            requests = list_password_reset_requests(
                page.data["user"]["user_id"]
            )
            records = get_login_records(
                page.data["user"]["user_id"]
            )

            pending_count = sum(
                1 for item in requests
                if item["status"] == "pending"
            )

            content.controls = [
                # HEADER
                section_title(
                    "Admin Panel",
                    "Manage accounts, password recovery, and system activity.",
                ),

                ft.Row(
                    controls=[
                        ft.Text(
                            f"Registered Users: {len(users)}",
                            color=colors["GREEN"],
                            weight=ft.FontWeight.BOLD,
                        ),
                        ft.Text(
                            f"Pending Recovery Requests: {pending_count}",
                            color=colors["GREEN"],
                            weight=ft.FontWeight.BOLD,
                        ),
                    ],
                    wrap=True,
                    spacing=20,
                ),

                # USER MANAGEMENT
                section_title(
                    "User Management",
                    "Registered accounts in KawatCamSur.",
                ),
            ]

            if users:
                for user in users:
                    content.controls.append(
                        make_card([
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
                                f"Role: {user['role']}",
                                color=colors["GREEN"],
                            ),
                        ])
                    )
            else:
                content.controls.append(
                    ft.Text("No registered users found.")
                )

            # PASSWORD RECOVERY
            content.controls.extend([
                section_title(
                    "Password Recovery Requests",
                    "Approve or reject requests submitted by users.",
                )
            ])

            if requests:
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
                                    content=ft.Text("Recovery code copied to clipboard."),
                                    actions=[
                                        ft.TextButton(
                                            "OK",
                                            on_click=lambda e: page.pop_dialog(),
                                        )
                                    ],
                                )
                            )

                        def approve_handler(e, reset_id=request["reset_id"]):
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
                                        title=ft.Text("Recovery Request Approved"),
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
                                                    copy_recovery_code, code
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

                        def reject_handler(e, reset_id=request["reset_id"]):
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

                    content.controls.append(make_card(controls))

            else:
                content.controls.append(
                    ft.Text(
                        "No password recovery requests.",
                        color=colors["MUTED"],
                    )
                )

            # LOGIN HISTORY
            content.controls.extend([
                section_title(
                    "Login History",
                    "Recent registration and login activity.",
                )
            ])

            if records:
                for record in records:
                    content.controls.append(
                        make_card([
                            ft.Text(
                                record["action"].replace("_", " ").title(),
                                weight=ft.FontWeight.BOLD,
                                color=colors["WHITE"],
                            ),
                            ft.Text(
                                f"User: {record['username'] or 'Unknown'}",
                                color=colors["MUTED"],
                            ),
                            ft.Text(
                                f"Email: {record['email'] or 'Unknown'}",
                                color=colors["MUTED"],
                            ),
                            ft.Text(
                                f"Date: {record['created_at']}",
                                color=colors["MUTED"],
                                size=11,
                            ),
                            ft.Text(
                                record["details"] or "",
                                color=colors["MUTED"],
                                size=11,
                            ),
                        ])
                    )
            else:
                content.controls.append(
                    ft.Text(
                        "No login records found.",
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

