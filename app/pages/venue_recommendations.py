import flet as ft

from app import theme
from database import add_venue, get_or_create_sport
from municipality_centers import pin_for


def build():
    colors = theme.get_colors()

    # =====================================
    # SELECTED SPORTS
    # =====================================

    selected_sports = set()

    # =====================================
    # VENUE NAME
    # =====================================

    venue_name = ft.TextField(
        label="Venue Name",
        hint_text="Enter the name of the sports venue",
        prefix_icon=ft.Icons.STADIUM,
        width=float("inf"),
        border_radius=10,
        border_color=colors["BORDER"],
        focused_border_color=colors["GREEN"],
        color=colors["WHITE"],
        label_style=ft.TextStyle(color=colors["MUTED"]),
        hint_style=ft.TextStyle(color=colors["MUTED"]),
    )

    # =====================================
    # MUNICIPALITY / CITY
    # =====================================

    municipality = ft.Dropdown(
        label="Municipality / City",
        hint_text="Select municipality or city",
        options=[
            ft.dropdown.Option(name)
            for name in [
                "Naga City", "Pili", "Iriga City", "Baao",
                "Bato", "Bombon", "Buhi", "Bula",
                "Cabusao", "Calabanga", "Camaligan", "Canaman",
                "Caramoan", "Del Gallego", "Gainza",
                "Garchitorena", "Goa", "Lagonoy", "Libmanan",
                "Lupi", "Magarao", "Milaor", "Minalabac",
                "Nabua", "Ocampo", "Pamplona", "Pasacao",
                "Presentacion", "Ragay", "Sagñay",
                "San Fernando", "San Jose", "Sipocot",
                "Siruma", "Tigaon", "Tinambac",
            ]
        ],
        width=float("inf"),
        border_radius=10,
        border_color=colors["BORDER"],
        focused_border_color=colors["GREEN"],
        color=colors["WHITE"],
        label_style=ft.TextStyle(color=colors["MUTED"]),
        text_size=14,
    )

    # =====================================
    # COMPLETE ADDRESS
    # =====================================

    address = ft.TextField(
        label="Complete Address",
        hint_text="Street, barangay, or nearby landmark",
        prefix_icon=ft.Icons.LOCATION_ON,
        width=float("inf"),
        border_radius=10,
        border_color=colors["BORDER"],
        focused_border_color=colors["GREEN"],
        color=colors["WHITE"],
        label_style=ft.TextStyle(color=colors["MUTED"]),
        hint_style=ft.TextStyle(color=colors["MUTED"]),
    )

    # =====================================
    # DESCRIPTION
    # =====================================

    description = ft.TextField(
        label="Venue Description",
        hint_text="Describe the venue and its facilities...",
        multiline=True,
        min_lines=3,
        max_lines=5,
        width=float("inf"),
        border_radius=10,
        border_color=colors["BORDER"],
        focused_border_color=colors["GREEN"],
        color=colors["WHITE"],
        label_style=ft.TextStyle(color=colors["MUTED"]),
        hint_style=ft.TextStyle(color=colors["MUTED"]),
    )

    # =====================================
    # OTHER SPORT TEXT FIELD
    # =====================================

    other_sport_field = ft.TextField(
        label="Specify Other Sport",
        hint_text="Enter the sport name",
        visible=False,
        width=float("inf"),
        border_radius=10,
        border_color=colors["BORDER"],
        focused_border_color=colors["GREEN"],
        color=colors["WHITE"],
        label_style=ft.TextStyle(color=colors["MUTED"]),
        hint_style=ft.TextStyle(color=colors["MUTED"]),
    )

    # =====================================
    # AVAILABLE SPORTS
    # =====================================

    sports = [
        "Basketball",
        "Volleyball",
        "Football",
        "Futsal",
        "Badminton",
        "Tennis",
        "Swimming",
        "Track and Field",
        "Table Tennis",
        "Cycling",
        "Martial Arts",
        "Other",
    ]

    sport_checkboxes = []

    for sport in sports:

        checkbox = ft.Checkbox(
            label=sport,
            value=False,
            active_color=colors["GREEN"],
            check_color=colors["WHITE"],
            label_style=ft.TextStyle(
                color=colors["WHITE"],
                size=13,
            ),
        )

        def on_sport_change(e, selected_sport=sport):

            if e.control.value:
                selected_sports.add(selected_sport)
            else:
                selected_sports.discard(selected_sport)

            if selected_sport == "Other":

                other_sport_field.visible = e.control.value

                if not e.control.value:
                    other_sport_field.value = ""

            e.page.update()

        checkbox.on_change = on_sport_change
        sport_checkboxes.append(checkbox)

    # =====================================
    # STATUS MESSAGE
    # =====================================

    status_message = ft.Text(
        "",
        size=13,
        color=colors["MUTED"],
    )

    # =====================================
    # SUBMIT VENUE
    # =====================================

    def submit_venue(e):

        if not venue_name.value or not venue_name.value.strip():

            status_message.value = "Please enter the venue name."
            status_message.color = ft.Colors.RED
            e.page.update()
            return

        if not municipality.value:

            status_message.value = (
                "Please select a municipality or city."
            )

            status_message.color = ft.Colors.RED
            e.page.update()
            return

        if not address.value or not address.value.strip():

            status_message.value = "Please enter the complete address."
            status_message.color = ft.Colors.RED
            e.page.update()
            return

        if not selected_sports:

            status_message.value = "Please select at least one sport."
            status_message.color = ft.Colors.RED
            e.page.update()
            return

        # VALIDATE OTHER SPORT

        if "Other" in selected_sports:

            if (
                not other_sport_field.value
                or not other_sport_field.value.strip()
            ):

                status_message.value = (
                    "Please specify the other sport."
                )

                status_message.color = ft.Colors.RED
                e.page.update()
                return

        if not description.value or not description.value.strip():

            status_message.value = (
                "Please provide a venue description."
            )

            status_message.color = ft.Colors.RED
            e.page.update()
            return

        # PREPARE SELECTED SPORTS

        submitted_sports = selected_sports.copy()

        if "Other" in submitted_sports:

            submitted_sports.discard("Other")

            submitted_sports.add(
                other_sport_field.value.strip()
            )

        user = (e.page.data or {}).get("user")

        if not user:

            status_message.value = "Please log in first."
            status_message.color = ft.Colors.RED
            e.page.update()
            return

        lat, lon = pin_for(municipality.value)

        try:

            sport_ids = [
                get_or_create_sport(s) for s in submitted_sports
            ]

            add_venue(
                name=venue_name.value.strip(),
                added_by=user["user_id"],
                sport_ids=sport_ids,
                address=address.value.strip(),
                municipality=municipality.value,
                description=description.value.strip(),
                latitude=lat,
                longitude=lon,
                status="approved",   # change to "pending" to require admin approval
            )

        except (ValueError, PermissionError) as err:

            status_message.value = str(err)
            status_message.color = ft.Colors.RED
            e.page.update()
            return

        status_message.value = (
            f"Venue '{venue_name.value.strip()}' was added to Sports Venues!"
        )

        status_message.color = colors["GREEN"]

        status_message.color = colors["GREEN"]

        # RESET FORM

        venue_name.value = ""
        municipality.value = None
        address.value = ""
        description.value = ""
        other_sport_field.value = ""
        other_sport_field.visible = False

        selected_sports.clear()

        for checkbox in sport_checkboxes:
            checkbox.value = False

        e.page.update()

    # =====================================
    # SUBMIT BUTTON
    # =====================================

    submit_button = ft.Button(
        "Submit Venue",
        icon=ft.Icons.SEND,
        bgcolor=colors["GREEN"],
        color="#0B1120",
        height=48,
        width=float("inf"),
        on_click=submit_venue,
    )

    # =====================================
    # SECTION HEADER
    # =====================================

    def section_header(icon, title, subtitle):

        return ft.Row(
            controls=[
                ft.Icon(
                    icon,
                    color=colors["GREEN"],
                    size=22,
                ),

                ft.Column(
                    controls=[
                        ft.Text(
                            title,
                            color=colors["WHITE"],
                            weight=ft.FontWeight.BOLD,
                            size=16,
                        ),

                        ft.Text(
                            subtitle,
                            color=colors["MUTED"],
                            size=12,
                        ),
                    ],
                    spacing=2,
                    expand=True,
                ),
            ],
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    # =====================================
    # RESPONSIVE SPORTS CHECKBOXES
    # =====================================

    sports_selection = ft.Row(
        controls=sport_checkboxes,
        wrap=True,
        spacing=10,
        run_spacing=8,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )

    # =====================================
    # FORM CARD
    # =====================================

    form_card = ft.Container(
        width=float("inf"),
        padding=18,
        bgcolor=colors["CARD"],
        border=ft.Border.all(1, colors["BORDER"]),
        border_radius=14,
        content=ft.Column(
            controls=[
                section_header(
                    ft.Icons.ADD_BUSINESS,
                    "Venue Information",
                    "Provide the basic information about the venue.",
                ),

                venue_name,
                municipality,
                address,

                ft.Divider(
                    color=colors["BORDER"],
                ),

                section_header(
                    ft.Icons.SPORTS,
                    "Available Sports",
                    "Select all sports available at this venue.",
                ),

                sports_selection,

                # APPEARS WHEN OTHER IS SELECTED

                other_sport_field,

                ft.Divider(
                    color=colors["BORDER"],
                ),

                section_header(
                    ft.Icons.DESCRIPTION,
                    "Additional Information",
                    "Tell users more about this sports venue.",
                ),

                description,
                status_message,
                submit_button,
            ],
            spacing=16,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
    )

    # =====================================
    # MAIN PAGE
    # =====================================

    return ft.Container(
        bgcolor=colors["BG"],
        expand=True,
        width=float("inf"),
        padding=12,
        content=ft.Column(
            controls=[
                ft.Text(
                    "Venue Recommendations",
                    size=30,
                    weight=ft.FontWeight.BOLD,
                    color=colors["WHITE"],
                ),

                ft.Text(
                    "Help the sports community discover more venues "
                    "around Camarines Sur.",
                    size=14,
                    color=colors["MUTED"],
                ),

                form_card,
            ],
            spacing=15,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
    )
