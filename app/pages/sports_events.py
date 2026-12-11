import sqlite3

import flet as ft

from app import theme
from app.auth import require_current_permission
from app.viewmodels.sports_events_viewmodel import SportsEventsViewModel


def build(page):
    user = require_current_permission(page, "view_sports_events")
    user_id = user["user_id"]
    role = user["role"]
    colors = theme.get_colors()
    sports_events_viewmodel = SportsEventsViewModel()

    can_manage = role in ("sports_organizer", "admin")

    content = ft.Column(
        spacing=16,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    event_list = ft.Column(spacing=12, tight=True)
    management_list = ft.Column(spacing=12, tight=True)
    status_text = ft.Text(size=13, color=colors["MUTED"])

    try:
        sports = sports_events_viewmodel.get_sports()
    except sqlite3.Error:
        sports = []

    def show_message(message, title="Sports Events"):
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

    def event_card(event, management=False):
        event_type = event["event_type"].replace("_", " ").title()
        event_status = event["status"].title()

        details = [
            ft.Text(
                event["title"],
                size=17,
                weight=ft.FontWeight.BOLD,
                color=colors["WHITE"],
            ),
            ft.Text(
                f'{event["sport"]} \u2022 {event_type}',
                size=13,
                color=colors["GREEN"],
            ),
            ft.Text(
                f'Date: {event["event_date"]}   Time: {event["start_time"]}'
                + (f' - {event["end_time"]}' if event.get("end_time") else ""),
                size=13,
                color=colors["MUTED"],
            ),
            ft.Text(
                f'Location: {event["location"]}',
                size=13,
                color=colors["MUTED"],
            ),
            ft.Text(
                f'Organizer: {event["organizer_name"]}',
                size=13,
                color=colors["MUTED"],
            ),
        ]

        if event.get("description"):
            details.append(
                ft.Text(
                    event["description"],
                    size=13,
                    color=colors["WHITE"],
                )
            )

        if management:
            details.append(
                ft.Text(
                    f"Status: {event_status}",
                    size=12,
                    color=(
                        colors["GREEN"]
                        if event["status"] == "published"
                        else ft.Colors.RED_400
                    ),
                )
            )

            actions = [
                ft.TextButton(
                    "Edit",
                    icon=ft.Icons.EDIT_OUTLINED,
                    on_click=lambda e, item=event: open_event_form(item),
                ),
                ft.TextButton(
                    "Delete",
                    icon=ft.Icons.DELETE_OUTLINE,
                    on_click=lambda e, item=event: confirm_delete(item),
                    style=ft.ButtonStyle(
                        color=ft.Colors.RED_400,
                    ),
                ),
            ]

            details.append(
                ft.Row(
                    controls=actions,
                    spacing=8,
                )
            )

        return ft.Container(
            padding=16,
            bgcolor=colors["CARD"],
            border=ft.Border.all(1, colors["BORDER"]),
            border_radius=12,
            content=ft.Column(
                controls=details,
                spacing=7,
                tight=True,
            ),
        )

    def refresh():
        try:
            published = sports_events_viewmodel.get_published_events()
            event_list.controls.clear()

            if published:
                event_list.controls.extend(
                    event_card(event)
                    for event in published
                )
            else:
                event_list.controls.append(
                    ft.Text(
                        "No published sports events yet.",
                        color=colors["MUTED"],
                    )
                )

            if can_manage:
                managed = sports_events_viewmodel.get_own_events(user_id)
                management_list.controls.clear()

                if managed:
                    management_list.controls.extend(
                        event_card(event, management=True)
                        for event in managed
                    )
                else:
                    management_list.controls.append(
                        ft.Text(
                            "You have not posted any sports events yet.",
                            color=colors["MUTED"],
                        )
                    )

            status_text.value = ""
        except sqlite3.Error:
            status_text.value = "Unable to load sports events. Please try again."

        page.update()

    def open_event_form(existing=None):
        editing = existing is not None

        title_field = ft.TextField(
            label="Event Title",
            value=existing["title"] if editing else "",
        )

        sport_dropdown = ft.Dropdown(
            label="Sport",
            value=str(existing["sport_id"]) if editing else (
                str(sports[0]["sport_id"]) if sports else None
            ),
            options=[
                ft.dropdown.Option(
                    str(sport["sport_id"]),
                    sport["name"],
                )
                for sport in sports
            ],
            disabled=not bool(sports),
        )

        type_dropdown = ft.Dropdown(
            label="Event Type",
            value=existing["event_type"] if editing else "tournament",
            options=[
                ft.dropdown.Option("tournament", "Tournament"),
                ft.dropdown.Option("match", "Match"),
            ],
        )

        location_field = ft.TextField(
            label="Venue / Location",
            value=existing["location"] if editing else "",
        )

        date_field = ft.TextField(
            label="Event Date",
            hint_text="YYYY-MM-DD",
            value=existing["event_date"] if editing else "",
        )

        start_field = ft.TextField(
            label="Start Time",
            hint_text="HH:MM (24-hour format)",
            value=existing["start_time"] if editing else "",
        )

        end_field = ft.TextField(
            label="End Time (Optional)",
            hint_text="HH:MM (24-hour format)",
            value=existing.get("end_time") or "" if editing else "",
        )

        description_field = ft.TextField(
            label="Description",
            multiline=True,
            min_lines=2,
            max_lines=4,
            value=existing.get("description") or "" if editing else "",
        )

        status_dropdown = ft.Dropdown(
            label="Publication Status",
            value=existing["status"] if editing else "published",
            options=[
                ft.dropdown.Option("published", "Published"),
                ft.dropdown.Option("cancelled", "Cancelled"),
            ],
        )

        def save_event(e):
            try:
                if not sport_dropdown.value:
                    raise ValueError("Please select a sport.")

                values = {
                    "title": title_field.value,
                    "sport_id": int(sport_dropdown.value),
                    "event_type": type_dropdown.value,
                    "location": location_field.value,
                    "event_date": date_field.value,
                    "start_time": start_field.value,
                    "description": description_field.value,
                    "end_time": end_field.value or None,
                }

                if editing:
                    sports_events_viewmodel.update_event(
                        event_id=existing["event_id"],
                        acting_user_id=user_id,
                        status=status_dropdown.value,
                        **values,
                    )
                else:
                    sports_events_viewmodel.create_event(
                        acting_user_id=user_id,
                        **values,
                    )

                page.pop_dialog()
                refresh()
                show_message(
                    "Sports event saved successfully."
                    if not editing
                    else "Sports event updated successfully."
                )

            except (ValueError, PermissionError) as error:
                show_message(str(error), "Unable to Save Event")
            except sqlite3.Error:
                show_message(
                    "The event could not be saved. Please check the details.",
                    "Unable to Save Event",
                )

        controls = [
            title_field,
            sport_dropdown,
            type_dropdown,
            location_field,
            date_field,
            start_field,
            end_field,
            description_field,
        ]

        if editing:
            controls.append(status_dropdown)

        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text(
                    "Edit Sports Event" if editing else "Create Sports Event"
                ),
                content=ft.Container(
                    width=450,
                    content=ft.Column(
                        controls=controls,
                        spacing=12,
                        tight=True,
                        scroll=ft.ScrollMode.AUTO,
                    ),
                ),
                actions=[
                    ft.TextButton(
                        "Cancel",
                        on_click=lambda e: page.pop_dialog(),
                    ),
                    ft.Button(
                        "Save Event",
                        on_click=save_event,
                        disabled=not bool(sports),
                    ),
                ],
            )
        )

    def confirm_delete(event):
        def apply_delete(e):
            try:
                sports_events_viewmodel.delete_event(
                    event["event_id"],
                    acting_user_id=user_id,
                )
                page.pop_dialog()
                refresh()
                show_message("Sports event deleted successfully.")
            except PermissionError as error:
                page.pop_dialog()
                show_message(str(error), "Unable to Delete Event")
            except sqlite3.Error:
                page.pop_dialog()
                show_message("The event could not be deleted. Please try again.", "Unable to Delete Event")

        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Delete Sports Event"),
                content=ft.Text(
                    f'Are you sure you want to delete "{event["title"]}"?'
                ),
                actions=[
                    ft.TextButton(
                        "Cancel",
                        on_click=lambda e: page.pop_dialog(),
                    ),
                    ft.TextButton(
                        "Delete",
                        on_click=apply_delete,
                        style=ft.ButtonStyle(
                            color=ft.Colors.RED_400,
                        ),
                    ),
                ],
            )
        )

    content.controls.extend([
        ft.Text(
            "Sports Events",
            size=26,
            weight=ft.FontWeight.BOLD,
            color=colors["WHITE"],
        ),
        ft.Text(
            "Browse published tournaments and matches in the community.",
            size=14,
            color=colors["MUTED"],
        ),
        status_text,
    ])

    if can_manage:
        content.controls.append(
            ft.Row(
                controls=[
                    ft.Text(
                        "Event Management",
                        size=19,
                        weight=ft.FontWeight.BOLD,
                        color=colors["WHITE"],
                    ),
                    ft.Container(expand=True),
                    ft.Button(
                        "Create Event",
                        icon=ft.Icons.ADD,
                        on_click=lambda e: open_event_form(),
                        bgcolor=colors["GREEN"],
                        color="#0B1120",
                    ),
                ]
            )
        )
        content.controls.append(management_list)

    content.controls.extend([
        ft.Text(
            "Published Events",
            size=19,
            weight=ft.FontWeight.BOLD,
            color=colors["WHITE"],
        ),
        event_list,
    ])

    refresh()
    return content



