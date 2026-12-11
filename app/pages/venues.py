
import asyncio
import json
import threading
import time
import urllib.parse
import urllib.request

import flet as ft
import flet_map as ftm

from app import theme
from database import list_venues


# =====================================
# NOMINATIM GEOCODING CACHE AND LIMITER
# =====================================

_nominatim_lock = threading.Lock()
_nominatim_cache = {}
_nominatim_last_request = 0.0


def _geocode_address_sync(address):
    global _nominatim_last_request

    normalized_address = address.strip().lower()

    # Check cached results first.
    with _nominatim_lock:
        if normalized_address in _nominatim_cache:
            return _nominatim_cache[normalized_address]

        # Respect the public Nominatim request limit.
        elapsed = time.monotonic() - _nominatim_last_request

        if elapsed < 1:
            time.sleep(1 - elapsed)

        _nominatim_last_request = time.monotonic()

    params = urllib.parse.urlencode({
        "q": f"{address}, Camarines Sur, Philippines",
        "format": "jsonv2",
        "limit": 1,
        "countrycodes": "ph",
    })

    url = (
        "https://nominatim.openstreetmap.org/search?"
        + params
    )

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "KawatCamSur/1.0",
            "Accept": "application/json",
        },
    )

    with urllib.request.urlopen(request, timeout=15) as response:
        results = json.loads(
            response.read().decode("utf-8")
        )

    if not results:
        return None

    result = {
        "latitude": float(results[0]["lat"]),
        "longitude": float(results[0]["lon"]),
        "display_name": results[0]["display_name"],
    }

    # Cache successful results.
    with _nominatim_lock:
        _nominatim_cache[normalized_address] = result

    return result


async def geocode_address(address):
    address = (address or "").strip()

    if not address:
        return None

    return await asyncio.to_thread(
        _geocode_address_sync,
        address,
    )


# =====================================
# BUILD SPORTS VENUES PAGE
# =====================================

def build():
    colors = theme.get_colors()

    # =====================================
    # SPORTS VENUE DATA
    # =====================================

    demo_venues = [
        {
            "name": "Metro Naga Sports Complex",
            "location": "Pacol, Naga City",
            "sports": [
                "Track and Field",
                "Swimming",
                "Basketball",
                "Volleyball",
                "Tennis",
            ],
            "description": (
                "Multi-purpose sports facility with "
                "athletic and recreational facilities."
            ),
            "latitude": 13.646685,
            "longitude": 123.236047,
        },
        {
            "name": "Freedom Sports Complex",
            "location": "Pili, Camarines Sur",
            "sports": [
                "Basketball",
                "Volleyball",
                "Football",
            ],
            "description": "Sports and recreation facility in Pili.",
            "latitude": 13.587,
            "longitude": 123.265,
        },
        {
            "name": "Pili Sports Arena",
            "location": "Pili, Camarines Sur",
            "sports": [
                "Basketball",
                "Volleyball",
            ],
            "description": "Local sports arena in Pili.",
            "latitude": 13.543,
            "longitude": 123.283,
        },
        {
            "name": "Iriga City Sports Complex",
            "location": "Iriga City, Camarines Sur",
            "sports": [
                "Track and Field",
                "Football",
                "Basketball",
            ],
            "description": (
                "Local sports facility serving the "
                "Iriga City area."
            ),
            "latitude": 13.427,
            "longitude": 123.414,
        },
    ]

    # =====================================
    # VENUES SAVED THROUGH THE FORM
    # =====================================

    DEFAULT_CENTER = (13.58, 123.28)

    def load_saved_venues():
        saved = []

        for row in list_venues():
            lat = row["latitude"]
            lon = row["longitude"]

            if lat is None or lon is None:
                lat, lon = DEFAULT_CENTER

            parts = [
                p for p in (
                    row["address"],
                    row["municipality"],
                ) if p
            ]

            saved.append({
                "name": row["name"],
                "location": ", ".join(parts) or "Camarines Sur",
                "sports": [
                    s.strip()
                    for s in (row["sports"] or "").split(",")
                    if s.strip()
                ],
                "description": (
                    row["description"]
                    or "No description provided."
                ),
                "latitude": lat,
                "longitude": lon,
            })

        return saved

    venues = demo_venues + load_saved_venues()

    # =====================================
    # SPORT FILTER CATEGORIES
    # =====================================

    base_categories = [
        "Basketball",
        "Volleyball",
        "Badminton",
        "Football",
        "Tennis",
        "Swimming",
        "Track and Field",
    ]

    extra_categories = sorted(
        {
            sport
            for venue in venues
            for sport in venue["sports"]
        } - set(base_categories)
    )

    categories = (
        ["All Sports"]
        + base_categories
        + extra_categories
    )

    selected_venue = None

    # =====================================
    # VENUE DETAILS
    # =====================================

    selected_name = ft.Text(
        "No venue selected",
        size=18,
        weight=ft.FontWeight.BOLD,
        color=colors["WHITE"],
    )

    selected_location = ft.Text(
        "Select a marker or venue card to view details.",
        size=13,
        color=colors["MUTED"],
    )

    selected_sports = ft.Text(
        "",
        size=13,
        color=colors["GREEN"],
    )

    selected_description = ft.Text(
        "",
        size=13,
        color=colors["MUTED"],
    )

    # =====================================
    # DIRECTIONS BUTTON
    # =====================================

    directions_button = ft.Button(
        "Get Directions",
        icon=ft.Icons.DIRECTIONS,
        disabled=True,
    )

    # =====================================
    # SEARCH
    # =====================================

    search_field = ft.TextField(
        hint_text="Search venue or location...",
        prefix_icon=ft.Icons.SEARCH,
        bgcolor=colors["CARD"],
        color=colors["WHITE"],
        border_color=colors["BORDER"],
        focused_border_color=colors["GREEN"],
        border_radius=10,
        text_size=14,
        expand=True,
    )

    # =====================================
    # SPORT FILTER
    # =====================================

    sport_dropdown = ft.Dropdown(
        label="Filter by sport",
        value="All Sports",
        options=[
            ft.dropdown.Option(category)
            for category in categories
        ],
        bgcolor=colors["CARD"],
        color=colors["WHITE"],
        border_color=colors["BORDER"],
        focused_border_color=colors["GREEN"],
        border_radius=10,
        text_size=14,
        expand=True,
    )

    # =====================================
    # ADDRESS GEOCODING SEARCH
    # =====================================

    address_field = ft.TextField(
        hint_text="Enter an address in Camarines Sur...",
        prefix_icon=ft.Icons.SEARCH,
        bgcolor=colors["CARD"],
        color=colors["WHITE"],
        border_color=colors["BORDER"],
        focused_border_color=colors["GREEN"],
        border_radius=10,
        text_size=14,
        expand=True,
    )

    geocode_status = ft.Text(
        "Search for an address to locate it on the map.",
        size=12,
        color=colors["MUTED"],
    )

    geocode_coordinates = ft.Text(
        "",
        size=12,
        color=colors["GREEN"],
    )

    geocode_button = ft.Button(
        "Find Coordinates",
        icon=ft.Icons.MY_LOCATION,
    )

    geocode_container = ft.Container(
        width=float("inf"),
        padding=15,
        bgcolor=colors["CARD"],
        border=ft.Border.all(1, colors["BORDER"]),
        border_radius=12,
        content=ft.Column(
            controls=[
                ft.Text(
                    "Find a Location",
                    size=17,
                    weight=ft.FontWeight.BOLD,
                    color=colors["WHITE"],
                ),
                address_field,
                geocode_button,
                geocode_status,
                geocode_coordinates,
            ],
            spacing=10,
        ),
    )

    # =====================================
    # MAP
    # =====================================

    marker_layer = ftm.MarkerLayer(markers=[])

    sports_map = ftm.Map(
        expand=True,
        initial_center=ftm.MapLatitudeLongitude(
            latitude=13.58,
            longitude=123.28,
        ),
        initial_zoom=9,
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
    )

    map_container = ft.Container(
        width=float("inf"),
        height=400,
        border=ft.Border.all(1, colors["BORDER"]),
        border_radius=12,
        clip_behavior=ft.ClipBehavior.HARD_EDGE,
        content=sports_map,
    )

    # =====================================
    # VENUE LIST
    # =====================================

    venue_list = ft.Column(
        spacing=10,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    result_count = ft.Text(
        "0 venues found",
        size=12,
        color=colors["MUTED"],
    )

    # =====================================
    # FILTER LOGIC
    # =====================================

    def get_filtered_venues():
        query = (
            search_field.value or ""
        ).strip().lower()

        selected_sport = (
            sport_dropdown.value or "All Sports"
        )

        results = []

        for venue in venues:
            searchable_text = (
                venue["name"]
                + " "
                + venue["location"]
                + " "
                + " ".join(venue["sports"])
            ).lower()

            matches_search = query in searchable_text

            matches_sport = (
                selected_sport == "All Sports"
                or selected_sport in venue["sports"]
            )

            if matches_search and matches_sport:
                results.append(venue)

        return results

    # =====================================
    # SELECT VENUE
    # =====================================

    async def select_venue(e, venue):
        nonlocal selected_venue

        selected_venue = venue

        selected_name.value = venue["name"]
        selected_location.value = venue["location"]

        selected_sports.value = (
            "Sports: " + ", ".join(venue["sports"])
        )

        selected_description.value = venue["description"]

        directions_button.url = (
            "https://www.google.com/maps/dir/?api=1"
            f"&destination={venue['latitude']},{venue['longitude']}"
        )

        directions_button.disabled = False

        marker_layer.markers = create_markers(
            get_filtered_venues()
        )

        venue_list.controls = [
            create_venue_card(v)
            for v in get_filtered_venues()
        ]

        await sports_map.center_on(
            point=ftm.MapLatitudeLongitude(
                latitude=venue["latitude"],
                longitude=venue["longitude"],
            ),
            zoom=14,
        )

        e.page.update()

    # =====================================
    # GEOCODING SEARCH HANDLER
    # =====================================

    async def find_address(e):
        address = (
            address_field.value or ""
        ).strip()

        if not address:
            geocode_status.value = (
                "Please enter an address first."
            )
            geocode_status.color = ft.Colors.RED
            e.page.update()
            return

        geocode_button.disabled = True

        geocode_status.value = (
            "Searching OpenStreetMap..."
        )
        geocode_status.color = colors["MUTED"]

        geocode_coordinates.value = ""

        e.page.update()

        try:
            result = await geocode_address(address)

            if result is None:
                geocode_status.value = (
                    "No matching location found. "
                    "Try a more complete address."
                )
                geocode_status.color = ft.Colors.RED
                return

            latitude = result["latitude"]
            longitude = result["longitude"]

            geocode_coordinates.value = (
                f"Latitude: {latitude:.6f} | "
                f"Longitude: {longitude:.6f}"
            )

            geocode_status.value = (
                f"Location found: {result['display_name']}"
            )

            geocode_status.color = colors["GREEN"]

            await sports_map.center_on(
                point=ftm.MapLatitudeLongitude(
                    latitude=latitude,
                    longitude=longitude,
                ),
                zoom=14,
            )

        except Exception as error:
            print(f"Geocoding error: {error}")

            geocode_status.value = (
                "Unable to contact OpenStreetMap. "
                "Please try again."
            )

            geocode_status.color = ft.Colors.RED

        finally:
            geocode_button.disabled = False
            e.page.update()

    geocode_button.on_click = find_address

    # =====================================
    # MARKER CLICK HANDLER
    # =====================================

    def marker_click_handler(venue):
        async def handle_click(e):
            await select_venue(e, venue)

        return handle_click

    # =====================================
    # CREATE MAP MARKERS
    # =====================================

    def create_markers(filtered_venues):
        markers = []

        for venue in filtered_venues:
            is_selected = (
                selected_venue is not None
                and selected_venue["name"] == venue["name"]
            )

            markers.append(
                ftm.Marker(
                    coordinates=ftm.MapLatitudeLongitude(
                        latitude=venue["latitude"],
                        longitude=venue["longitude"],
                    ),
                    width=55,
                    height=55,
                    content=ft.IconButton(
                        icon=ft.Icons.LOCATION_ON,
                        icon_size=44 if is_selected else 36,
                        icon_color=ft.Colors.RED,
                        tooltip=venue["name"],
                        on_click=marker_click_handler(venue),
                    ),
                )
            )

        return markers

    # =====================================
    # CREATE VENUE CARDS
    # =====================================

    def create_venue_card(venue):
        is_selected = (
            selected_venue is not None
            and selected_venue["name"] == venue["name"]
        )

        async def card_click(e):
            await select_venue(e, venue)

        return ft.Container(
            width=float("inf"),
            padding=15,
            bgcolor=(
                colors["ACTIVE_BG"]
                if is_selected
                else colors["CARD"]
            ),
            border=ft.Border.all(
                1,
                colors["GREEN"]
                if is_selected
                else colors["BORDER"],
            ),
            border_radius=12,
            on_click=card_click,
            ink=True,
            content=ft.Row(
                controls=[
                    ft.Container(
                        width=42,
                        height=42,
                        border_radius=10,
                        bgcolor=colors["ACTIVE_BG"],
                        alignment=ft.Alignment.CENTER,
                        content=ft.Icon(
                            ft.Icons.SPORTS,
                            color=colors["GREEN"],
                            size=23,
                        ),
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(
                                venue["name"],
                                size=14,
                                weight=ft.FontWeight.BOLD,
                                color=colors["WHITE"],
                                max_lines=2,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                            ft.Text(
                                venue["location"],
                                size=12,
                                color=colors["MUTED"],
                            ),
                            ft.Text(
                                ", ".join(venue["sports"]),
                                size=11,
                                color=colors["GREEN"],
                            ),
                        ],
                        spacing=4,
                        expand=True,
                    ),
                    ft.Icon(
                        ft.Icons.CHEVRON_RIGHT,
                        color=colors["MUTED"],
                    ),
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10,
            ),
        )

    # =====================================
    # UPDATE SEARCH RESULTS
    # =====================================

    def update_results(e=None):
        nonlocal selected_venue

        filtered_venues = get_filtered_venues()

        if (
            selected_venue is not None
            and selected_venue not in filtered_venues
        ):
            selected_venue = None

            selected_name.value = "No venue selected"

            selected_location.value = (
                "Select a marker or venue card to view details."
            )

            selected_sports.value = ""
            selected_description.value = ""

            directions_button.disabled = True
            directions_button.url = None

        marker_layer.markers = create_markers(
            filtered_venues
        )

        venue_list.controls = [
            create_venue_card(venue)
            for venue in filtered_venues
        ]

        if not filtered_venues:
            venue_list.controls.append(
                ft.Container(
                    width=float("inf"),
                    padding=20,
                    bgcolor=colors["CARD"],
                    border_radius=12,
                    content=ft.Text(
                        "No venues found. "
                        "Try another search or filter.",
                        color=colors["MUTED"],
                        text_align=ft.TextAlign.CENTER,
                    ),
                )
            )

        result_count.value = (
            f"{len(filtered_venues)} venue(s) found"
        )

        if e is not None:
            e.page.update()

    # =====================================
    # RESET FILTERS
    # =====================================

    def reset_filters(e):
        search_field.value = ""
        sport_dropdown.value = "All Sports"

        update_results(e)

    search_field.on_change = update_results
    sport_dropdown.on_select = update_results

    # =====================================
    # RESPONSIVE SEARCH AND FILTERS
    # =====================================

    filters_container = ft.Container(
        width=float("inf"),
        padding=15,
        bgcolor=colors["CARD"],
        border=ft.Border.all(1, colors["BORDER"]),
        border_radius=12,
        content=ft.Column(
            controls=[
                search_field,
                ft.Row(
                    controls=[
                        sport_dropdown,
                        ft.IconButton(
                            icon=ft.Icons.RESTART_ALT,
                            icon_color=colors["GREEN"],
                            tooltip="Reset filters",
                            on_click=reset_filters,
                        ),
                    ],
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            ],
            spacing=12,
        ),
    )

    # =====================================
    # SELECTED VENUE DETAILS
    # =====================================

    details_container = ft.Container(
        width=float("inf"),
        padding=18,
        bgcolor=colors["CARD"],
        border=ft.Border.all(1, colors["BORDER"]),
        border_radius=12,
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.LOCATION_ON,
                            color=ft.Colors.RED,
                        ),
                        ft.Text(
                            "Venue Details",
                            size=17,
                            weight=ft.FontWeight.BOLD,
                            color=colors["WHITE"],
                        ),
                    ],
                    spacing=8,
                ),
                selected_name,
                selected_location,
                selected_sports,
                ft.Divider(color=colors["BORDER"]),
                selected_description,
                directions_button,
            ],
            spacing=8,
            horizontal_alignment=ft.CrossAxisAlignment.START,
        ),
    )

    # =====================================
    # PAGE LAYOUT
    # =====================================

    page_container = ft.Container(
        width=float("inf"),
        bgcolor=colors["BG"],
        expand=True,
        content=ft.Column(
            controls=[
                ft.Text(
                    "Sports Venues",
                    size=30,
                    weight=ft.FontWeight.BOLD,
                    color=colors["WHITE"],
                ),
                ft.Text(
                    "Discover sports facilities around Camarines Sur.",
                    size=14,
                    color=colors["MUTED"],
                ),
                filters_container,

                # NEW GEOCODING SEARCH
                geocode_container,

                result_count,
                ft.Text(
                    "Explore on Map",
                    size=19,
                    weight=ft.FontWeight.BOLD,
                    color=colors["WHITE"],
                ),
                map_container,
                details_container,
                ft.Text(
                    "Available Venues",
                    size=20,
                    weight=ft.FontWeight.BOLD,
                    color=colors["WHITE"],
                ),
                venue_list,
                ft.Text(
                    "Some listings are sample data. "
                    "Verify each facility before visiting.",
                    size=11,
                    color=colors["MUTED"],
                ),
            ],
            spacing=15,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
    )

    # =====================================
    # INITIAL RESULTS
    # =====================================

    update_results()

    return page_container
