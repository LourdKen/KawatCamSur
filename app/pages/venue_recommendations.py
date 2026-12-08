
import flet as ft
import flet_map as ftm

from app import theme
<<<<<<< HEAD
from database import add_venue, get_or_create_sport
=======
from database import get_or_create_sport
from app.repositories.venue_repository import submit_venue
from municipality_centers import pin_for
>>>>>>> 5f8cddc175f3455abe4a26315e370ec5f4dac39b


def build():
    colors = theme.get_colors()

    # =====================================
    # SELECTED SPORTS AND MAP LOCATION
    # =====================================

    selected_sports = set()

    selected_location = {
        "latitude": None,
        "longitude": None,
    }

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
    # OTHER SPORT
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
    # MAP LOCATION DISPLAY
    # =====================================

    location_status = ft.Text(
        "No location selected. Click the map to place a pin.",
        size=13,
        color=colors["MUTED"],
    )

    coordinates_text = ft.Text(
        "Latitude: Not selected | Longitude: Not selected",
        size=12,
        color=colors["MUTED"],
    )

    # =====================================
    # MAP MARKER LAYER
    # =====================================

    marker_layer = ftm.MarkerLayer(
        markers=[]
    )

    # =====================================
    # MAP TAP HANDLER
    # =====================================

    def select_map_location(e: ftm.MapTapEvent):

        latitude = e.coordinates.latitude
        longitude = e.coordinates.longitude

        selected_location["latitude"] = latitude
        selected_location["longitude"] = longitude

        # Remove previous pin and place the new one.

        marker_layer.markers.clear()

        marker_layer.markers.append(
            ftm.Marker(
                coordinates=ftm.MapLatitudeLongitude(
                    latitude=latitude,
                    longitude=longitude,
                ),
                width=45,
                height=45,
                content=ft.Icon(
                    ft.Icons.LOCATION_ON,
                    color=ft.Colors.RED,
                    size=42,
                ),
            )
        )

        location_status.value = "Venue location selected!"
        location_status.color = colors["GREEN"]

        coordinates_text.value = (
            f"Latitude: {latitude:.6f} | "
            f"Longitude: {longitude:.6f}"
        )

        coordinates_text.color = colors["WHITE"]

        e.page.update()

    # =====================================
    # INTERACTIVE OPENSTREETMAP
    # =====================================

    venue_map = ft.Container(
        height=380,
        width=float("inf"),
        border=ft.Border.all(
            1,
            colors["BORDER"],
        ),
        border_radius=12,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        content=ftm.Map(
            expand=True,

            initial_center=ftm.MapLatitudeLongitude(
                latitude=13.58,
                longitude=123.28,
            ),

            initial_zoom=9,

            on_tap=select_map_location,

            layers=[
                ftm.TileLayer(
                    url_template=(
                        "https://tile.openstreetmap.org/"
                        "{z}/{x}/{y}.png"
                    ),
                    user_agent_package_name="kawatcamsur/1.0",
                ),

                marker_layer,

                ftm.SimpleAttribution(
                    text="© OpenStreetMap contributors"
                ),
            ],
        ),
    )

    # =====================================
    # STATUS MESSAGE
    # =====================================

    status_message = ft.Text(
        "",
        size=13,
        color=colors["MUTED"],
    )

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
    )

    # =====================================
    # SUBMIT VENUE
    # =====================================

    def submit_venue(e):

        # VALIDATE VENUE NAME

        if not venue_name.value or not venue_name.value.strip():

            status_message.value = "Please enter the venue name."
            status_message.color = ft.Colors.RED
            e.page.update()
            return

        # VALIDATE MUNICIPALITY

        if not municipality.value:

            status_message.value = (
                "Please select a municipality or city."
            )

            status_message.color = ft.Colors.RED
            e.page.update()
            return

        # VALIDATE ADDRESS

        if not address.value or not address.value.strip():

            status_message.value = "Please enter the complete address."
            status_message.color = ft.Colors.RED
            e.page.update()
            return

        # VALIDATE MAP LOCATION

        if (
            selected_location["latitude"] is None
            or selected_location["longitude"] is None
        ):

            status_message.value = (
                "Please select the exact venue location on the map."
            )

            status_message.color = ft.Colors.RED
            e.page.update()
            return

        # VALIDATE SPORTS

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

        # VALIDATE DESCRIPTION

        if not description.value or not description.value.strip():

            status_message.value = (
                "Please provide a venue description."
            )

            status_message.color = ft.Colors.RED
            e.page.update()
            return

        # PREPARE SPORTS

        submitted_sports = selected_sports.copy()

        if "Other" in submitted_sports:

            submitted_sports.discard("Other")

            submitted_sports.add(
                other_sport_field.value.strip()
            )

        # GET CURRENT USER

        user = (e.page.data or {}).get("user")

        if not user:

            status_message.value = "Please log in first."
            status_message.color = ft.Colors.RED
            e.page.update()
            return

        # =====================================
        # SAVE VENUE
        # =====================================

        submit_button.disabled = True

        status_message.value = "Saving venue..."
        status_message.color = colors["MUTED"]

        e.page.update()

        try:

            sport_ids = [
                get_or_create_sport(s)
                for s in submitted_sports
            ]

            submit_venue(
                name=venue_name.value.strip(),
                added_by=user["user_id"],
                sport_ids=sport_ids,
                address=address.value.strip(),
                municipality=municipality.value,
                description=description.value.strip(),
<<<<<<< HEAD

                latitude=selected_location["latitude"],
                longitude=selected_location["longitude"],

                status="approved",
=======
                latitude=lat,
                longitude=lon,
>>>>>>> 5f8cddc175f3455abe4a26315e370ec5f4dac39b
            )

        except (ValueError, PermissionError) as err:

            status_message.value = str(err)
            status_message.color = ft.Colors.RED

            submit_button.disabled = False
            e.page.update()
            return

        except Exception as err:

            print(f"Venue submission error: {err}")

            status_message.value = (
                "Something went wrong while saving the venue."
            )

            status_message.color = ft.Colors.RED

            submit_button.disabled = False
            e.page.update()
            return

        # =====================================
        # SUCCESS MESSAGE
        # =====================================

        status_message.value = (
            f"Venue '{venue_name.value.strip()}' "
            "was successfully added to Sports Venues!"
        )

        status_message.color = colors["GREEN"]

        # =====================================
        # RESET FORM
        # =====================================

        venue_name.value = ""
        municipality.value = None
        address.value = ""
        description.value = ""

        other_sport_field.value = ""
        other_sport_field.visible = False

        selected_sports.clear()

        for checkbox in sport_checkboxes:
            checkbox.value = False

        # RESET SELECTED MAP LOCATION

        selected_location["latitude"] = None
        selected_location["longitude"] = None

        marker_layer.markers.clear()

        location_status.value = (
            "No location selected. Click the map to place a pin."
        )

        location_status.color = colors["MUTED"]

        coordinates_text.value = (
            "Latitude: Not selected | Longitude: Not selected"
        )

        coordinates_text.color = colors["MUTED"]

        submit_button.disabled = False

        e.page.update()

    submit_button.on_click = submit_venue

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

                # MAP LOCATION SECTION

                section_header(
                    ft.Icons.MAP,
                    "Pin Venue Location",
                    "Navigate the map and click the exact location "
                    "of your sports venue.",
                ),

                ft.Text(
                    "Instructions: You can zoom in, zoom out, "
                    "and drag the map. Click the exact venue location "
                    "to place your pin.",
                    size=12,
                    color=colors["MUTED"],
                ),

                venue_map,

                location_status,
                coordinates_text,

                ft.Divider(
                    color=colors["BORDER"],
                ),

                # SPORTS SECTION

                section_header(
                    ft.Icons.SPORTS,
                    "Available Sports",
                    "Select all sports available at this venue.",
                ),

                sports_selection,
                other_sport_field,

                ft.Divider(
                    color=colors["BORDER"],
                ),

                # DESCRIPTION SECTION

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
