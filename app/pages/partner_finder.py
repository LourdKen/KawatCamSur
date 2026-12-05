
import flet as ft
from app import theme


def build():
    colors = theme.get_colors()

    # SAMPLE PLAYER DATA
    players = [
        {
            "name": "Alex Reyes",
            "sport": "Basketball",
            "skill": "Intermediate",
            "location": "Naga City",
            "description": "Looking for teammates for weekend basketball games.",
        },
        {
            "name": "Jordan Santos",
            "sport": "Volleyball",
            "skill": "Beginner",
            "location": "Pili",
            "description": "New to volleyball and looking for friendly players.",
        },
        {
            "name": "Chris Mendoza",
            "sport": "Badminton",
            "skill": "Advanced",
            "location": "Iriga City",
            "description": "Looking for competitive badminton partners.",
        },
        {
            "name": "Sam Garcia",
            "sport": "Football",
            "skill": "Intermediate",
            "location": "Naga City",
            "description": "Interested in joining regular football matches.",
        },
        {
            "name": "Taylor Cruz",
            "sport": "Basketball",
            "skill": "Beginner",
            "location": "Pili",
            "description": "Looking for people to practice basketball with.",
        },
        {
            "name": "Morgan Flores",
            "sport": "Swimming",
            "skill": "Advanced",
            "location": "Iriga City",
            "description": "Looking for swimming training partners.",
        },
        {
            "name": "Jamie Lopez",
            "sport": "Volleyball",
            "skill": "Intermediate",
            "location": "Naga City",
            "description": "Available for volleyball games during weekends.",
        },
        {
            "name": "Riley Torres",
            "sport": "Badminton",
            "skill": "Beginner",
            "location": "Pili",
            "description": "Looking for someone to learn and practice with.",
        },
    ]

    sports = [
        "All Sports",
        "Basketball",
        "Volleyball",
        "Badminton",
        "Football",
        "Swimming",
        "Tennis",
        "Futsal",
        "Cycling",
        "Track and Field",
    ]

    locations = [
        "All Locations",
        "Naga City",
        "Pili",
        "Iriga City",
    ]

    skill_levels = [
        "All Levels",
        "Beginner",
        "Intermediate",
        "Advanced",
    ]

    # RESULTS
    results_count = ft.Text(
        "",
        color=colors["MUTED"],
        size=13,
    )

    status_message = ft.Text(
        "",
        color=colors["GREEN"],
        size=13,
    )

    player_list = ft.Column(
        spacing=12,
        controls=[],
    )

    # CONNECT BUTTON ACTION
    def connect_player(e, player):
        status_message.value = (
            f"Connection request to {player['name']} is a demo. "
            "Real connection requests will be added later."
        )
        status_message.color = colors["GREEN"]
        e.page.update()

    # PLAYER CARD
    def create_player_card(player):
        initials = "".join(
            word[0] for word in player["name"].split()[:2]
        ).upper()

        return ft.Container(
            padding=18,
            bgcolor=colors["CARD"],
            border=ft.Border.all(1, colors["BORDER"]),
            border_radius=12,
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Container(
                                width=48,
                                height=48,
                                alignment=ft.Alignment.CENTER,
                                bgcolor=colors["ACTIVE_BG"],
                                border_radius=24,
                                content=ft.Text(
                                    initials,
                                    color=colors["GREEN"],
                                    weight=ft.FontWeight.BOLD,
                                    size=16,
                                ),
                            ),

                            ft.Column(
                                controls=[
                                    ft.Text(
                                        player["name"],
                                        color=colors["WHITE"],
                                        weight=ft.FontWeight.BOLD,
                                        size=16,
                                    ),
                                    ft.Row(
                                        controls=[
                                            ft.Icon(
                                                ft.Icons.LOCATION_ON,
                                                color=colors["MUTED"],
                                                size=14,
                                            ),
                                            ft.Text(
                                                player["location"],
                                                color=colors["MUTED"],
                                                size=12,
                                            ),
                                        ],
                                        spacing=4,
                                    ),
                                ],
                                spacing=3,
                                expand=True,
                            ),

                            ft.Container(
                                padding=8,
                                bgcolor=colors["ACTIVE_BG"],
                                border_radius=8,
                                content=ft.Text(
                                    player["skill"],
                                    color=colors["GREEN"],
                                    size=11,
                                    weight=ft.FontWeight.BOLD,
                                ),
                            ),
                        ],
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),

                    ft.Divider(
                        color=colors["BORDER"],
                    ),

                    ft.Row(
                        controls=[
                            ft.Icon(
                                ft.Icons.SPORTS,
                                color=colors["GREEN"],
                                size=18,
                            ),
                            ft.Text(
                                player["sport"],
                                color=colors["WHITE"],
                                weight=ft.FontWeight.W_500,
                                size=14,
                            ),
                        ],
                        spacing=8,
                    ),

                    ft.Text(
                        player["description"],
                        color=colors["MUTED"],
                        size=13,
                    ),

                    ft.Row(
                        controls=[
                            ft.Button(
                                "Connect",
                                icon=ft.Icons.PERSON_ADD,
                                bgcolor=colors["GREEN"],
                                color="#0B1120",
                                on_click=lambda e, p=player: connect_player(e, p),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.END,
                    ),
                ],
                spacing=12,
            ),
        )

    # FILTERING FUNCTION
    def update_players(e=None):
        search_text = (
            search_field.value or ""
        ).strip().lower()

        selected_sport = sport_filter.value
        selected_location = location_filter.value
        selected_skill = skill_filter.value

        filtered_players = []

        for player in players:

            if (
                selected_sport != "All Sports"
                and player["sport"] != selected_sport
            ):
                continue

            if (
                selected_location != "All Locations"
                and player["location"] != selected_location
            ):
                continue

            if (
                selected_skill != "All Levels"
                and player["skill"] != selected_skill
            ):
                continue

            searchable_text = (
                player["name"] + " "
                + player["sport"] + " "
                + player["location"] + " "
                + player["skill"] + " "
                + player["description"]
            ).lower()

            if (
                search_text
                and search_text not in searchable_text
            ):
                continue

            filtered_players.append(player)

        player_list.controls.clear()

        for player in filtered_players:
            player_list.controls.append(
                create_player_card(player)
            )

        results_count.value = (
            f"{len(filtered_players)} player(s) found"
        )

        # EMPTY RESULTS
        if not filtered_players:
            player_list.controls.append(
                ft.Container(
                    padding=30,
                    bgcolor=colors["CARD"],
                    border=ft.Border.all(1, colors["BORDER"]),
                    border_radius=12,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Column(
                        controls=[
                            ft.Icon(
                                ft.Icons.SEARCH_OFF,
                                color=colors["MUTED"],
                                size=40,
                            ),
                            ft.Text(
                                "No players found",
                                color=colors["WHITE"],
                                weight=ft.FontWeight.BOLD,
                                size=16,
                            ),
                            ft.Text(
                                "Try changing your search or filters.",
                                color=colors["MUTED"],
                                size=13,
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8,
                    ),
                )
            )

        if e is not None:
            e.page.update()

    # SEARCH FIELD
    search_field = ft.TextField(
        hint_text="Search players or sports...",
        prefix_icon=ft.Icons.SEARCH,
        expand=True,
        bgcolor=colors["CARD"],
        border_radius=10,
        border_color=colors["BORDER"],
        focused_border_color=colors["GREEN"],
        color=colors["WHITE"],
        hint_style=ft.TextStyle(
            color=colors["MUTED"]
        ),
        cursor_color=colors["GREEN"],
        on_change=lambda e: update_players(e),
    )

    # SPORT FILTER
    sport_filter = ft.Dropdown(
        label="Sport",
        value="All Sports",
        options=[
            ft.dropdown.Option(s)
            for s in sports
        ],
        bgcolor=colors["CARD"],
        border_radius=10,
        border_color=colors["BORDER"],
        focused_border_color=colors["GREEN"],
        color=colors["WHITE"],
        expand=True,
        on_select=lambda e: update_players(e),
    )

    # LOCATION FILTER
    location_filter = ft.Dropdown(
        label="Location",
        value="All Locations",
        options=[
            ft.dropdown.Option(l)
            for l in locations
        ],
        bgcolor=colors["CARD"],
        border_radius=10,
        border_color=colors["BORDER"],
        focused_border_color=colors["GREEN"],
        color=colors["WHITE"],
        expand=True,
        on_select=lambda e: update_players(e),
    )

    # SKILL FILTER
    skill_filter = ft.Dropdown(
        label="Skill Level",
        value="All Levels",
        options=[
            ft.dropdown.Option(s)
            for s in skill_levels
        ],
        bgcolor=colors["CARD"],
        border_radius=10,
        border_color=colors["BORDER"],
        focused_border_color=colors["GREEN"],
        color=colors["WHITE"],
        expand=True,
        on_select=lambda e: update_players(e),
    )

    # RESET FILTERS
    def reset_filters(e):
        search_field.value = ""
        sport_filter.value = "All Sports"
        location_filter.value = "All Locations"
        skill_filter.value = "All Levels"
        status_message.value = ""

        update_players()
        e.page.update()

    # INITIAL PLAYER LIST
    update_players()

    # MAIN PAGE
    return ft.Container(
        bgcolor=colors["BG"],
        expand=True,
        padding=20,
        content=ft.Column(
            controls=[

                # PAGE TITLE
                ft.Text(
                    "Find Sports Partners",
                    size=30,
                    weight=ft.FontWeight.BOLD,
                    color=colors["WHITE"],
                ),

                ft.Text(
                    "Discover players with similar sports interests "
                    "around Camarines Sur.",
                    size=14,
                    color=colors["MUTED"],
                ),

                # SEARCH AND FILTER CARD
                ft.Container(
                    padding=20,
                    bgcolor=colors["CARD"],
                    border=ft.Border.all(1, colors["BORDER"]),
                    border_radius=12,
                    content=ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Icon(
                                        ft.Icons.FILTER_LIST,
                                        color=colors["GREEN"],
                                    ),
                                    ft.Text(
                                        "Find Your Sports Partner",
                                        color=colors["WHITE"],
                                        weight=ft.FontWeight.BOLD,
                                        size=16,
                                    ),
                                ],
                                spacing=10,
                            ),

                            search_field,

                            ft.Row(
                                controls=[
                                    sport_filter,
                                    location_filter,
                                    skill_filter,
                                ],
                                spacing=10,
                                wrap=True,
                            ),

                            ft.Row(
                                controls=[
                                    ft.TextButton(
                                        "Reset Filters",
                                        icon=ft.Icons.RESTART_ALT,
                                        on_click=reset_filters,
                                    ),
                                ],
                                alignment=ft.MainAxisAlignment.END,
                            ),
                        ],
                        spacing=14,
                    ),
                ),

                # PLAYER RESULTS HEADER
                ft.Row(
                    controls=[
                        ft.Text(
                            "Available Players",
                            color=colors["WHITE"],
                            weight=ft.FontWeight.BOLD,
                            size=18,
                        ),
                        ft.Container(expand=True),
                        results_count,
                    ],
                ),

                status_message,

                # PLAYER CARDS
                player_list,
            ],
            spacing=16,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        ),
    )
