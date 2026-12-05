
import flet as ft
from app import theme
from database import list_partner_profiles


# =====================================
# SAMPLE PLAYER DATA
# =====================================

PLAYERS = [
    {"name": "Alex Reyes", "sport": "Basketball", "skill": "Intermediate", "location": "Naga City"},
    {"name": "Jordan Santos", "sport": "Volleyball", "skill": "Beginner", "location": "Pili"},
    {"name": "Chris Mendoza", "sport": "Badminton", "skill": "Advanced", "location": "Iriga City"},
]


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

        # Group sports belonging to the same user.
        grouped_players = {}

        for row in profile_rows:

            player_id = row["user_id"]

            if player_id not in grouped_players:
                grouped_players[player_id] = {
                    "name": row["name"],
                    "location": row["location"] or "Location not provided",
                    "bio": row["bio"] or "",
                    "sports": [],
                    "skills": [],
                }

            if row["sport"]:
                grouped_players[player_id]["sports"].append(
                    row["sport"]
                )

            if row["skill"]:
                skill = row["skill"].capitalize()

                if skill not in grouped_players[player_id]["skills"]:
                    grouped_players[player_id]["skills"].append(skill)

        # Convert grouped records into player cards.
        for player in grouped_players.values():

            if not player["sports"]:
                continue

            registered_players.append({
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

    # Combine database players with the existing samples.
    players = []

    for player in PLAYERS:
        players.append({
            **player,
            "sports": [player["sport"]],
            "bio": "",
            "registered": False,
        })

    players.extend(registered_players)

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
            "Showing sample players only."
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
        on_select=lambda e: handle_sport_select(e),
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
        on_change=lambda e: refresh_players(e),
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
        on_select=lambda e: refresh_players(e),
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
        on_select=lambda e: refresh_players(e),
    )

    # =================================
    # PLAYER CARD
    # =================================

    def make_player_card(player):

        initials = "".join(
            part[0]
            for part in player["name"].split()[:2]
        ).upper()

        def connect(e):

            status_text.value = (
                f"Connection request sent to "
                f"{player['name']}! (Demo only)"
            )

            e.page.update()

        player_info = ft.Column(
            expand=True,
            spacing=5,
            controls=[
                ft.Text(
                    player["name"],
                    color=colors["WHITE"],
                    weight=ft.FontWeight.BOLD,
                    size=15,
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
            ],
        )

        avatar = ft.Container(
            width=46,
            height=46,
            bgcolor=colors["ACTIVE_BG"],
            border_radius=23,
            alignment=ft.Alignment.CENTER,
            content=ft.Text(
                initials,
                color=colors["GREEN"],
                weight=ft.FontWeight.BOLD,
            ),
        )

        connect_button = ft.Button(
            "Connect",
            on_click=connect,
            bgcolor=colors["GREEN"],
            color="#0B1120",
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=8),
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
                    connect_button,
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
                                "Try adjusting your search or filters.",
                                color=colors["MUTED"],
                                size=12,
                                text_align=ft.TextAlign.CENTER,
                            ),
                        ],
                    ),
                )
            )

        count_text.value = (
            f"{len(matches)} players available"
        )

        if e is not None:
            e.page.update()

    # =================================
    # SPORT SELECTION HANDLER
    # =================================

    def handle_sport_select(e):

        if sport_dropdown.value == "Other":
            other_sport_field.visible = True

        else:
            other_sport_field.visible = False
            other_sport_field.value = ""

        refresh_players(e)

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

    search_field.on_change = refresh_players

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
