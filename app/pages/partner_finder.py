
import flet as ft
from app import theme
from database import (
    get_connection,
    list_partner_profiles,
    create_connection_request,
    respond_to_connection_request,
)


# =====================================
# CAMARINES SUR LOCATIONS
# =====================================

LOCATIONS = [
    "All Locations",
    "Baao", "Balatan", "Bato", "Bombon", "Buhi", "Bula",
    "Cabusao", "Calabanga", "Camaligan", "Canaman",
    "Caramoan", "Del Gallego", "Gainza", "Garchitorena",
    "Goa", "Iriga City", "Lagonoy", "Libmanan", "Lupi",
    "Magarao", "Milaor", "Minalabac", "Nabua", "Naga City",
    "Ocampo", "Pamplona", "Pasacao", "Pili", "Presentacion",
    "Ragay", "Sagñay", "San Fernando", "San Jose",
    "Sipocot", "Siruma", "Tigaon", "Tinambac",
]


# =====================================
# SPORTS
# =====================================

SPORTS = [
    "All Sports",
    "Basketball",
    "Volleyball",
    "Badminton",
    "Football",
    "Swimming",
    "Tennis",
    "Table Tennis",
    "Running",
    "Cycling",
    "Chess",
    "Martial Arts",
    "Other",
]


# =====================================
# FIND PARTNERS PAGE
# =====================================

def build(current_user_id=None):

    colors = theme.get_colors()

    # ---------------------------------
    # LOAD REGISTERED PLAYERS
    # ---------------------------------

    registered_players = []
    database_error = False

    try:
        profile_rows = list_partner_profiles(current_user_id)
        grouped_players = {}

        for row in profile_rows:

            player_id = row["user_id"]

            # NEVER DISPLAY THE LOGGED-IN USER
            if current_user_id is not None and player_id == current_user_id:
                continue

            if player_id not in grouped_players:
                grouped_players[player_id] = {
                    "user_id": player_id,
                    "name": row["name"],
                    "location": row["location"] or "Location not provided",
                    "bio": row["bio"] or "",
                    "sports": [],
                    "skills": [],
                }

            if row["sport"]:
                if row["sport"] not in grouped_players[player_id]["sports"]:
                    grouped_players[player_id]["sports"].append(
                        row["sport"]
                    )

            if row["skill"]:
                skill = row["skill"].capitalize()

                if skill not in grouped_players[player_id]["skills"]:
                    grouped_players[player_id]["skills"].append(skill)

        for player in grouped_players.values():

            if not player["sports"]:
                continue

            registered_players.append({
                "user_id": player["user_id"],
                "name": player["name"],
                "sport": ", ".join(player["sports"]),
                "sports": player["sports"],
                "skill": ", ".join(player["skills"]) or "Not specified",
                "location": player["location"],
                "bio": player["bio"],
                "registered": True,
            })

    except Exception as error:
        print("Unable to load registered players:", error)
        database_error = True

    players = registered_players

    # ---------------------------------
    # SEARCH
    # ---------------------------------

    search_field = ft.TextField(
        hint_text="Search by name, sport, or location",
        prefix=ft.Icon(
            ft.Icons.SEARCH,
            color=colors["MUTED"],
        ),
        bgcolor=colors["CARD"],
        color=colors["WHITE"],
        hint_style=ft.TextStyle(color=colors["MUTED"]),
        border=ft.InputBorder.NONE,
        border_radius=10,
        content_padding=15,
        height=50,
        expand=True,
    )

    # ---------------------------------
    # PLAYER RESULTS
    # ---------------------------------

    player_list = ft.Column(
        spacing=12,
        tight=True,
    )

    count_text = ft.Text(
        color=colors["MUTED"],
        size=13,
    )

    status_text = ft.Text(
        color=colors["GREEN"],
        size=13,
    )

    if database_error:
        status_text.value = (
            "Registered players could not be loaded. "
            "Please check your database connection."
        )
        status_text.color = ft.Colors.RED

    # ---------------------------------
    # SPORT DROPDOWN
    # ---------------------------------

    sport_dropdown = ft.Dropdown(
        value="All Sports",
        options=[
            ft.dropdown.Option(sport)
            for sport in SPORTS
        ],
        bgcolor=colors["CARD"],
        color=colors["WHITE"],
        border=ft.InputBorder.NONE,
        border_radius=10,
        content_padding=12,
        expand=True,
        text_size=13,
    )

    # ---------------------------------
    # CUSTOM SPORT INPUT
    # ---------------------------------

    other_sport_field = ft.TextField(
        hint_text="Enter your specific sport",
        prefix=ft.Icon(
            ft.Icons.SPORTS,
            color=colors["MUTED"],
        ),
        bgcolor=colors["CARD"],
        color=colors["WHITE"],
        hint_style=ft.TextStyle(color=colors["MUTED"]),
        border=ft.InputBorder.NONE,
        border_radius=10,
        content_padding=12,
        expand=True,
        visible=False,
    )

    # ---------------------------------
    # LOCATION DROPDOWN
    # ---------------------------------

    location_dropdown = ft.Dropdown(
        value="All Locations",
        options=[
            ft.dropdown.Option(location)
            for location in LOCATIONS
        ],
        bgcolor=colors["CARD"],
        color=colors["WHITE"],
        border=ft.InputBorder.NONE,
        border_radius=10,
        content_padding=12,
        expand=True,
        text_size=13,
    )

    # ---------------------------------
    # SKILL DROPDOWN
    # ---------------------------------

    skill_dropdown = ft.Dropdown(
        value="All Levels",
        options=[
            ft.dropdown.Option("All Levels"),
            ft.dropdown.Option("Beginner"),
            ft.dropdown.Option("Intermediate"),
            ft.dropdown.Option("Advanced"),
        ],
        bgcolor=colors["CARD"],
        color=colors["WHITE"],
        border=ft.InputBorder.NONE,
        border_radius=10,
        content_padding=12,
        expand=True,
        text_size=13,
    )

    # =================================
    # CONNECTION STATUS
    # =================================

    def get_relationship(player_id):

        if current_user_id is None:
            return "none", None

        if player_id == current_user_id:
            return "self", None

        conn = get_connection()

        try:
            row = conn.execute(
                """
                SELECT request_id, sender_id, receiver_id, status
                FROM connection_requests
                WHERE (
                    sender_id = ? AND receiver_id = ?
                )
                OR (
                    sender_id = ? AND receiver_id = ?
                )
                ORDER BY request_id DESC
                """,
                (
                    current_user_id,
                    player_id,
                    player_id,
                    current_user_id,
                ),
            ).fetchall()

            for request in row:
                if request["status"] == "accepted":
                    return "connected", request["request_id"]

            for request in row:
                if (
                    request["status"] == "pending"
                    and request["receiver_id"] == current_user_id
                ):
                    return "incoming", request["request_id"]

            for request in row:
                if (
                    request["status"] == "pending"
                    and request["sender_id"] == current_user_id
                ):
                    return "sent", request["request_id"]

            return "none", None

        finally:
            conn.close()

    # =================================
    # PUBLIC PROFILE DIALOG
    # =================================

    def open_public_profile(player):

        relationship, request_id = get_relationship(
            player["user_id"]
        )

        initials = "".join(
            part[0]
            for part in player["name"].split()[:2]
        ).upper()

        def close_profile(e):
            e.page.pop_dialog()

        def refresh_profile(e=None):
            page = e.page if e else None
            if page:
                page.pop_dialog()
                refresh_players()

        def send_request(e):

            if current_user_id is None:
                status_text.value = "Please log in first."
                status_text.color = ft.Colors.RED
                e.page.pop_dialog()
                e.page.update()
                return

            try:
                create_connection_request(
                    current_user_id,
                    player["user_id"],
                )

                status_text.value = (
                    f"Connection request sent to {player['name']}!"
                )
                status_text.color = colors["GREEN"]

                refresh_profile(e)

            except (ValueError, PermissionError) as error:
                status_text.value = str(error)
                status_text.color = ft.Colors.RED
                e.page.update()

            except Exception as error:
                print("Connection request error:", error)
                status_text.value = "Unable to send request."
                status_text.color = ft.Colors.RED
                e.page.update()

        def respond(action, e):

            try:
                respond_to_connection_request(
                    authenticated_receiver_id=current_user_id,
                    request_id=request_id,
                    decision=action,
                )

                status_text.value = (
                    "Connection accepted."
                    if action == "accepted"
                    else "Connection request declined."
                )
                status_text.color = colors["GREEN"]

                refresh_profile(e)

            except Exception as error:
                print("Unable to respond to request:", error)
                status_text.value = "Unable to process request."
                status_text.color = ft.Colors.RED
                e.page.update()

        if relationship == "connected":
            connection_controls = [
                ft.Text(
                    "✓ Connected",
                    color=colors["GREEN"],
                    weight=ft.FontWeight.BOLD,
                )
            ]

        elif relationship == "sent":
            connection_controls = [
                ft.Text(
                    "Request Sent",
                    color=colors["MUTED"],
                    weight=ft.FontWeight.BOLD,
                )
            ]

        elif relationship == "incoming":
            connection_controls = [
                ft.Button(
                    "Accept",
                    bgcolor=colors["GREEN"],
                    color="#0B1120",
                    on_click=lambda e: respond("accepted", e),
                ),
                ft.TextButton(
                    "Decline",
                    style=ft.ButtonStyle(
                        color=ft.Colors.RED_400,
                    ),
                    on_click=lambda e: respond("declined", e),
                ),
            ]

        else:
            connection_controls = [
                ft.Button(
                    "Connect",
                    bgcolor=colors["GREEN"],
                    color="#0B1120",
                    on_click=send_request,
                )
            ]

        profile_dialog = ft.AlertDialog(
            modal=True,

            title=ft.Text(
                "Player Profile",
                color=colors["WHITE"],
                weight=ft.FontWeight.BOLD,
            ),

            content=ft.Container(
                width=380,
                content=ft.Column(
                    tight=True,
                    scroll=ft.ScrollMode.AUTO,
                    spacing=14,
                    controls=[

                        ft.Row(
                            controls=[
                                ft.Container(
                                    width=58,
                                    height=58,
                                    border_radius=50,
                                    bgcolor=colors["ACTIVE_BG"],
                                    alignment=ft.Alignment.CENTER,
                                    content=ft.Text(
                                        initials,
                                        size=20,
                                        color=colors["GREEN"],
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                ),

                                ft.Column(
                                    expand=True,
                                    spacing=4,
                                    controls=[
                                        ft.Text(
                                            player["name"],
                                            size=18,
                                            weight=ft.FontWeight.BOLD,
                                            color=colors["WHITE"],
                                        ),
                                        ft.Text(
                                            "KawatCamSur Player",
                                            size=12,
                                            color=colors["MUTED"],
                                        ),
                                    ],
                                ),
                            ],
                            spacing=12,
                        ),

                        ft.Divider(color=colors["BORDER"]),

                        ft.Text(
                            "Location",
                            weight=ft.FontWeight.BOLD,
                            color=colors["WHITE"],
                        ),
                        ft.Text(
                            player["location"],
                            color=colors["MUTED"],
                        ),

                        ft.Text(
                            "Sports",
                            weight=ft.FontWeight.BOLD,
                            color=colors["WHITE"],
                        ),
                        ft.Text(
                            player["sport"],
                            color=colors["GREEN"],
                        ),

                        ft.Text(
                            "Skill Level",
                            weight=ft.FontWeight.BOLD,
                            color=colors["WHITE"],
                        ),
                        ft.Text(
                            player["skill"],
                            color=colors["MUTED"],
                        ),

                        ft.Text(
                            "About Me",
                            weight=ft.FontWeight.BOLD,
                            color=colors["WHITE"],
                        ),
                        ft.Text(
                            player["bio"] or "This player has not added a bio yet.",
                            color=colors["MUTED"],
                        ),

                        ft.Divider(color=colors["BORDER"]),

                        ft.Row(
                            controls=connection_controls,
                            alignment=ft.MainAxisAlignment.END,
                            wrap=True,
                        ),
                    ],
                ),
            ),

            actions=[
                ft.TextButton(
                    "Close",
                    on_click=close_profile,
                )
            ],

            bgcolor=colors["CARD"],
        )

        return profile_dialog

    # =================================
    # PLAYER CARD
    # =================================

    def make_player_card(player):

        initials = "".join(
            part[0]
            for part in player["name"].split()[:2]
        ).upper()

        relationship, request_id = get_relationship(
            player["user_id"]
        )

        def open_profile(e):
            e.page.show_dialog(
                open_public_profile(player)
            )
            e.page.update()

        def connect(e):

            if current_user_id is None:
                status_text.value = (
                    "Please log in to send a connection request."
                )
                status_text.color = ft.Colors.RED
                e.page.update()
                return

            try:
                create_connection_request(
                    current_user_id,
                    player["user_id"],
                )

                status_text.value = (
                    f"Connection request sent to {player['name']}!"
                )
                status_text.color = colors["GREEN"]

                refresh_players()

            except (ValueError, PermissionError) as error:
                status_text.value = str(error)
                status_text.color = ft.Colors.RED
                e.page.update()

            except Exception as error:
                print("Connection request error:", error)
                status_text.value = "Unable to send connection request."
                status_text.color = ft.Colors.RED
                e.page.update()

        def respond(action, e):

            try:
                respond_to_connection_request(
                    authenticated_receiver_id=current_user_id,
                    request_id=request_id,
                    decision=action,
                )

                status_text.value = (
                    "Connection accepted."
                    if action == "accepted"
                    else "Connection request declined."
                )
                status_text.color = colors["GREEN"]

                refresh_players()

            except Exception as error:
                print("Connection response error:", error)
                status_text.value = "Unable to process request."
                status_text.color = ft.Colors.RED
                e.page.update()

        if relationship == "connected":

            connection_button = ft.TextButton(
                "✓ Connected",
                style=ft.ButtonStyle(
                    color=colors["GREEN"],
                ),
            )

        elif relationship == "sent":

            connection_button = ft.TextButton(
                "Request Sent",
                disabled=True,
            )

        elif relationship == "incoming":

            connection_button = ft.Row(
                spacing=3,
                controls=[
                    ft.IconButton(
                        icon=ft.Icons.CHECK,
                        tooltip="Accept request",
                        icon_color=colors["GREEN"],
                        on_click=lambda e: respond("accepted", e),
                    ),
                    ft.IconButton(
                        icon=ft.Icons.CLOSE,
                        tooltip="Decline request",
                        icon_color=ft.Colors.RED_400,
                        on_click=lambda e: respond("declined", e),
                    ),
                ],
            )

        else:

            connection_button = ft.Button(
                "Connect",
                on_click=connect,
                bgcolor=colors["GREEN"],
                color="#0B1120",
                style=ft.ButtonStyle(
                    shape=ft.RoundedRectangleBorder(radius=8),
                ),
            )

        player_info = ft.Column(
            expand=True,
            spacing=5,
            controls=[
                ft.TextButton(
                    player["name"],
                    on_click=open_profile,
                    style=ft.ButtonStyle(
                        color=colors["WHITE"],
                        padding=0,
                    ),
                ),

                ft.Text(
                    player["sport"],
                    color=colors["GREEN"],
                    size=12,
                ),

                ft.Row(
                    wrap=True,
                    spacing=10,
                    run_spacing=5,
                    controls=[
                        ft.Row(
                            spacing=3,
                            controls=[
                                ft.Icon(
                                    ft.Icons.LOCATION_ON_OUTLINED,
                                    size=13,
                                    color=colors["MUTED"],
                                ),
                                ft.Text(
                                    player["location"],
                                    size=11,
                                    color=colors["MUTED"],
                                ),
                            ],
                        ),

                        ft.Row(
                            spacing=3,
                            controls=[
                                ft.Icon(
                                    ft.Icons.STAR_OUTLINE,
                                    size=13,
                                    color=colors["MUTED"],
                                ),
                                ft.Text(
                                    player["skill"],
                                    size=11,
                                    color=colors["MUTED"],
                                ),
                            ],
                        ),
                    ],
                ),

                ft.TextButton(
                    "View Profile",
                    icon=ft.Icons.PERSON_OUTLINE,
                    on_click=open_profile,
                    style=ft.ButtonStyle(
                        color=colors["GREEN"],
                        padding=0,
                    ),
                ),
            ],
        )

        avatar = ft.Container(
            width=46,
            height=46,
            bgcolor=colors["ACTIVE_BG"],
            border_radius=23,
            alignment=ft.Alignment.CENTER,
            on_click=open_profile,
            ink=True,
            content=ft.Text(
                initials,
                color=colors["GREEN"],
                weight=ft.FontWeight.BOLD,
            ),
        )

        return ft.Container(
            width=float("inf"),
            padding=16,
            bgcolor=colors["CARD"],
            border=ft.Border.all(1, colors["BORDER"]),
            border_radius=12,
            content=ft.Row(
                spacing=12,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    avatar,
                    player_info,
                    connection_button,
                ],
            ),
        )

    # =================================
    # REFRESH FILTER RESULTS
    # =================================

    def refresh_players(e=None):

        search = (
            search_field.value or ""
        ).lower().strip()

        selected_sport = (
            sport_dropdown.value or "All Sports"
        )

        selected_location = (
            location_dropdown.value or "All Locations"
        )

        selected_skill = (
            skill_dropdown.value or "All Levels"
        )

        custom_sport = (
            other_sport_field.value or ""
        ).strip().lower()

        matches = []

        for player in players:

            # SECOND SAFEGUARD: NEVER SHOW YOUR OWN PROFILE
            if (
                current_user_id is not None
                and player["user_id"] == current_user_id
            ):
                continue

            player_sport = player["sport"].lower()

            player_sports = [
                sport.lower()
                for sport in player["sports"]
            ]

            search_match = (
                search in player["name"].lower()
                or search in player_sport
                or search in player["location"].lower()
            )

            if selected_sport == "All Sports":
                sport_match = True

            elif selected_sport == "Other":
                sport_match = (
                    bool(custom_sport)
                    and custom_sport in player_sports
                )

            else:
                sport_match = (
                    selected_sport.lower() in player_sports
                )

            location_match = (
                selected_location == "All Locations"
                or player["location"].lower()
                == selected_location.lower()
            )

            player_skills = [
                skill.strip()
                for skill in player["skill"].split(",")
            ]

            skill_match = (
                selected_skill == "All Levels"
                or selected_skill in player_skills
            )

            if (
                search_match
                and sport_match
                and location_match
                and skill_match
            ):
                matches.append(player)

        player_list.controls.clear()

        if matches:

            for player in matches:
                player_list.controls.append(
                    make_player_card(player)
                )

        else:

            player_list.controls.append(
                ft.Container(
                    width=float("inf"),
                    padding=30,
                    bgcolor=colors["CARD"],
                    border_radius=12,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8,
                        controls=[
                            ft.Icon(
                                ft.Icons.SEARCH_OFF,
                                size=36,
                                color=colors["MUTED"],
                            ),

                            ft.Text(
                                "No players found",
                                color=colors["WHITE"],
                                weight=ft.FontWeight.BOLD,
                            ),

                            ft.Text(
                                "No registered players match your search or filters.",
                                color=colors["MUTED"],
                                size=12,
                                text_align=ft.TextAlign.CENTER,
                            ),
                        ],
                    ),
                )
            )

        count_text.value = (
            f"{len(matches)} registered players available"
        )

        if e is not None:
            e.page.update()

    # =================================
    # FILTER HANDLERS
    # =================================

    search_field.on_change = refresh_players
    other_sport_field.on_change = refresh_players
    location_dropdown.on_select = refresh_players
    skill_dropdown.on_select = refresh_players

    def handle_sport_select(e):

        if sport_dropdown.value == "Other":
            other_sport_field.visible = True

        else:
            other_sport_field.visible = False
            other_sport_field.value = ""

        refresh_players(e)

    sport_dropdown.on_select = handle_sport_select

    # =================================
    # RESET FILTERS
    # =================================

    def reset_filters(e):

        search_field.value = ""
        sport_dropdown.value = "All Sports"
        other_sport_field.value = ""
        other_sport_field.visible = False
        location_dropdown.value = "All Locations"
        skill_dropdown.value = "All Levels"
        status_text.value = ""

        refresh_players(e)

    # =================================
    # FILTER CARD
    # =================================

    filter_card = ft.Container(
        width=float("inf"),
        padding=14,
        bgcolor=colors["CARD"],
        border_radius=12,
        content=ft.Column(
            spacing=12,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                ft.Text(
                    "Find your playing partner",
                    size=15,
                    weight=ft.FontWeight.BOLD,
                    color=colors["WHITE"],
                ),

                search_field,

                ft.Text(
                    "SPORT",
                    size=11,
                    weight=ft.FontWeight.BOLD,
                    color=colors["MUTED"],
                ),

                sport_dropdown,
                other_sport_field,

                ft.Text(
                    "LOCATION",
                    size=11,
                    weight=ft.FontWeight.BOLD,
                    color=colors["MUTED"],
                ),

                location_dropdown,

                ft.Text(
                    "SKILL LEVEL",
                    size=11,
                    weight=ft.FontWeight.BOLD,
                    color=colors["MUTED"],
                ),

                skill_dropdown,

                ft.Row(
                    alignment=ft.MainAxisAlignment.END,
                    controls=[
                        ft.TextButton(
                            "Reset filters",
                            icon=ft.Icons.RESTART_ALT,
                            on_click=reset_filters,
                            style=ft.ButtonStyle(
                                color=colors["GREEN"],
                            ),
                        ),
                    ],
                ),
            ],
        ),
    )

    # =================================
    # INITIAL RESULTS
    # =================================

    refresh_players()

    # =================================
    # PAGE LAYOUT
    # =================================

    return ft.Container(
        expand=True,
        width=float("inf"),
        bgcolor=colors["BG"],
        padding=12,
        content=ft.Column(
            expand=True,
            spacing=16,
            scroll=ft.ScrollMode.AUTO,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                ft.Column(
                    spacing=5,
                    controls=[
                        ft.Text(
                            "Find Sports Partners",
                            size=27,
                            weight=ft.FontWeight.BOLD,
                            color=colors["WHITE"],
                        ),

                        ft.Text(
                            "Find people to play and train with around Camarines Sur.",
                            size=13,
                            color=colors["MUTED"],
                        ),
                    ],
                ),

                filter_card,

                ft.Column(
                    spacing=4,
                    controls=[
                        ft.Text(
                            "Available Players",
                            size=19,
                            weight=ft.FontWeight.BOLD,
                            color=colors["WHITE"],
                        ),

                        count_text,
                    ],
                ),

                status_text,
                player_list,
            ],
        ),
    )
