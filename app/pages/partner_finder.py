import flet as ft
from app import theme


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


def build():
    colors = theme.get_colors()

    selected_sport = "All Sports"
    selected_location = "All Locations"
    selected_skill = "All Levels"

    search_field = ft.TextField(
        hint_text="Search by name, sport, or location",
        prefix=ft.Icon(ft.Icons.SEARCH, color=colors["MUTED"]),
        bgcolor=colors["CARD"],
        color=colors["WHITE"],
        hint_style=ft.TextStyle(color=colors["MUTED"]),
        border=ft.InputBorder.NONE,
        border_radius=10,
        content_padding=15,
        height=50,
        expand=True,
    )

    player_list = ft.Column(spacing=12, tight=True)

    count_text = ft.Text(
        color=colors["MUTED"],
        size=13,
    )

    status_text = ft.Text(
        color=colors["GREEN"],
        size=13,
    )

    sport_dropdown = ft.Dropdown(
        value="All Sports",
        options=[
            ft.dropdown.Option("All Sports"),
            ft.dropdown.Option("Basketball"),
            ft.dropdown.Option("Volleyball"),
            ft.dropdown.Option("Badminton"),
            ft.dropdown.Option("Football"),
            ft.dropdown.Option("Swimming"),
        ],
        bgcolor=colors["CARD"],
        color=colors["WHITE"],
        border=ft.InputBorder.NONE,
        border_radius=10,
        content_padding=12,
        expand=True,
        text_size=13,
    )

    location_dropdown = ft.Dropdown(
        value="All Locations",
        options=[
            ft.dropdown.Option("All Locations"),
            ft.dropdown.Option("Naga City"),
            ft.dropdown.Option("Pili"),
            ft.dropdown.Option("Iriga City"),
        ],
        bgcolor=colors["CARD"],
        color=colors["WHITE"],
        border=ft.InputBorder.NONE,
        border_radius=10,
        content_padding=12,
        expand=True,
        text_size=13,
    )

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

    def make_player_card(player):
        initials = "".join(
            part[0] for part in player["name"].split()[:2]
        ).upper()

        def connect(e):
            status_text.value = (
                f"Connection request sent to {player['name']}! (Demo only)"
            )
            e.page.update()

        return ft.Container(
            padding=16,
            bgcolor=colors["CARD"],
            border=ft.Border.all(1, colors["BORDER"]),
            border_radius=12,
            content=ft.Row(
                spacing=12,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Container(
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
                    ),
                    ft.Column(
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
                    ),
                    ft.Button(
                        "Connect",
                        on_click=connect,
                        bgcolor=colors["GREEN"],
                        color="#0B1120",
                        style=ft.ButtonStyle(
                            shape=ft.RoundedRectangleBorder(radius=8),
                        ),
                    ),
                ],
            ),
        )

    def refresh_players(e=None):
        search = (search_field.value or "").lower().strip()
        sport = sport_dropdown.value or "All Sports"
        location = location_dropdown.value or "All Locations"
        skill = skill_dropdown.value or "All Levels"

        matches = []

        for player in PLAYERS:
            search_match = (
                search in player["name"].lower()
                or search in player["sport"].lower()
                or search in player["location"].lower()
            )

            sport_match = (
                sport == "All Sports" or player["sport"] == sport
            )

            location_match = (
                location == "All Locations"
                or player["location"] == location
            )

            skill_match = (
                skill == "All Levels" or player["skill"] == skill
            )

            if search_match and sport_match and location_match and skill_match:
                matches.append(player)

        player_list.controls.clear()

        if matches:
            for player in matches:
                player_list.controls.append(make_player_card(player))
        else:
            player_list.controls.append(
                ft.Container(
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
                            ),
                        ],
                    ),
                )
            )

        count_text.value = f"{len(matches)} players available"

        if e is not None:
            e.page.update()

    def reset_filters(e):
        search_field.value = ""
        sport_dropdown.value = "All Sports"
        location_dropdown.value = "All Locations"
        skill_dropdown.value = "All Levels"
        status_text.value = ""
        refresh_players()
        e.page.update()

    search_field.on_change = refresh_players
    sport_dropdown.on_select = refresh_players
    location_dropdown.on_select = refresh_players
    skill_dropdown.on_select = refresh_players

    refresh_players()

    return ft.Container(
        expand=True,
        bgcolor=colors["BG"],
        padding=20,
        content=ft.Column(
            expand=True,
            spacing=18,
            scroll=ft.ScrollMode.AUTO,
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

                ft.Container(
                    padding=14,
                    bgcolor=colors["CARD"],
                    border_radius=12,
                    content=ft.Column(
                        spacing=12,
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
                ),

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