
import flet as ft
from app import theme


# =====================================
# SAMPLE PLAYER DATA
# =====================================

PLAYERS = [
    {"name": "Alex Reyes", "sport": "Basketball", "skill": "Intermediate", "location": "Naga City"},
    {"name": "Jordan Santos", "sport": "Volleyball", "skill": "Beginner", "location": "Pili"},
    {"name": "Chris Mendoza", "sport": "Badminton", "skill": "Advanced", "location": "Iriga City"},
    {"name": "Sam Garcia", "sport": "Football", "skill": "Intermediate", "location": "Naga City"},
    {"name": "Taylor Cruz", "sport": "Basketball", "skill": "Beginner", "location": "Pili"},
    {"name": "Morgan Flores", "sport": "Swimming", "skill": "Advanced", "location": "Iriga City"},
    {"name": "Jamie Lopez", "sport": "Volleyball", "skill": "Intermediate", "location": "Naga City"},
    {"name": "Riley Torres", "sport": "Badminton", "skill": "Beginner", "location": "Pili"},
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

def build():

    colors = theme.get_colors()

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

        for player in PLAYERS:

            player_sport = player["sport"].lower()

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
                    and player_sport == custom_sport
                )

            else:
                sport_match = (
                    player_sport == selected_sport.lower()
                )

            location_match = (
                selected_location == "All Locations"
                or player["location"].lower()
                == selected_location.lower()
            )

            skill_match = (
                selected_skill == "All Levels"
                or player["skill"] == selected_skill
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
