import flet as ft
from app import theme


def section_header(title, subtitle=None):
    colors = theme.get_colors()

    controls = [
        ft.Text(
            title,
            size=20,
            weight=ft.FontWeight.BOLD,
            color=colors["WHITE"],
        )
    ]

    if subtitle:
        controls.append(
            ft.Text(
                subtitle,
                size=13,
                color=colors["MUTED"],
            )
        )

    return ft.Column(
        controls=controls,
        spacing=5,
    )


def info_card(title, description, icon):
    colors = theme.get_colors()

    return ft.Container(
        col={"xs": 12, "sm": 6, "md": 6, "lg": 6},
        padding=18,
        bgcolor=colors["CARD"],
        border=ft.Border.all(1, colors["BORDER"]),
        border_radius=14,
        content=ft.Column(
            controls=[
                ft.Container(
                    width=46,
                    height=46,
                    bgcolor=colors["ACTIVE_BG"],
                    border_radius=12,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Icon(
                        icon,
                        color=colors["GREEN"],
                        size=24,
                    ),
                ),
                ft.Text(
                    title,
                    size=16,
                    weight=ft.FontWeight.BOLD,
                    color=colors["WHITE"],
                ),
                ft.Text(
                    description,
                    size=13,
                    color=colors["MUTED"],
                ),
            ],
            spacing=10,
            horizontal_alignment=ft.CrossAxisAlignment.START,
        ),
    )


def build():
    colors = theme.get_colors()

    return ft.Container(
        bgcolor=colors["BG"],
        expand=True,
        padding=ft.Padding(left=12, right=12, top=14, bottom=14),
        content=ft.Column(
            controls=[

                # PAGE HEADER
                ft.Column(
                    controls=[
                        ft.Text(
                            "About KawatCamSur",
                            size=28,
                            weight=ft.FontWeight.BOLD,
                            color=colors["WHITE"],
                        ),
                        ft.Text(
                            "Your local sports community platform.",
                            size=14,
                            color=colors["MUTED"],
                        ),
                    ],
                    spacing=5,
                ),

                # HERO SECTION
                ft.Container(
                    width=float("inf"),
                    padding=20,
                    bgcolor=colors["CARD"],
                    border=ft.Border.all(1, colors["BORDER"]),
                    border_radius=18,
                    content=ft.Column(
                        controls=[
                            ft.Text(
                                "WELCOME TO KAWATCAMSUR",
                                size=11,
                                weight=ft.FontWeight.BOLD,
                                color=colors["GREEN"],
                            ),
                            ft.Text(
                                "Connect. Play. Discover.",
                                size=26,
                                weight=ft.FontWeight.BOLD,
                                color=colors["WHITE"],
                            ),
                            ft.Text(
                                "KawatCamSur is a web-based sports community "
                                "platform designed to help people in Camarines "
                                "Sur find sports partners, discover sports "
                                "venues, and share recommendations for places "
                                "where they can enjoy their favorite activities.",
                                size=14,
                                color=colors["MUTED"],
                            ),
                            ft.Row(
                                controls=[
                                    ft.Icon(
                                        ft.Icons.LOCATION_ON,
                                        color=colors["GREEN"],
                                        size=18,
                                    ),
                                    ft.Text(
                                        "Camarines Sur, Philippines",
                                        size=13,
                                        color=colors["WHITE"],
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                ],
                                spacing=7,
                                wrap=True,
                            ),
                        ],
                        spacing=12,
                        horizontal_alignment=ft.CrossAxisAlignment.START,
                    ),
                ),

                # ABOUT SECTION
                section_header("What is KawatCamSur?"),

                ft.Container(
                    width=float("inf"),
                    padding=18,
                    bgcolor=colors["CARD"],
                    border=ft.Border.all(1, colors["BORDER"]),
                    border_radius=14,
                    content=ft.Text(
                        "KawatCamSur aims to make finding sports partners "
                        "and sports facilities easier and more accessible. "
                        "Instead of searching in different places, users "
                        "can use one platform to connect with other sports "
                        "enthusiasts and explore places to play within "
                        "Camarines Sur.\n\n"
                        "The platform also encourages community participation "
                        "by allowing users to recommend sports venues that "
                        "other members may discover and visit.",
                        size=14,
                        color=colors["MUTED"],
                    ),
                ),

                # FEATURES
                section_header(
                    "Website Features",
                    "Explore what you can do with KawatCamSur.",
                ),

                ft.ResponsiveRow(
                    controls=[
                        info_card(
                            "Find Sports Partners",
                            "Discover other people who share your "
                            "sports interests and find potential "
                            "partners to play with.",
                            ft.Icons.GROUP,
                        ),
                        info_card(
                            "Sports Venues",
                            "Explore sports facilities and locations "
                            "around Camarines Sur through an interactive map.",
                            ft.Icons.MAP_OUTLINED,
                        ),
                        info_card(
                            "Venue Recommendations",
                            "Submit and share information about sports "
                            "venues that you recommend to the community.",
                            ft.Icons.RECOMMEND,
                        ),
                        info_card(
                            "User Profiles",
                            "Create your profile and share your location, "
                            "sports interests, and skill level.",
                            ft.Icons.PERSON_OUTLINE,
                        ),
                    ],
                    spacing=12,
                    run_spacing=12,
                ),

                # PURPOSE AND MISSION
                section_header("Our Purpose"),

                ft.Container(
                    width=float("inf"),
                    padding=18,
                    bgcolor=colors["CARD"],
                    border=ft.Border.all(1, colors["BORDER"]),
                    border_radius=14,
                    content=ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Icon(
                                        ft.Icons.FLAG_OUTLINED,
                                        color=colors["GREEN"],
                                        size=23,
                                    ),
                                    ft.Text(
                                        "Our Mission",
                                        size=16,
                                        weight=ft.FontWeight.BOLD,
                                        color=colors["WHITE"],
                                    ),
                                ],
                                spacing=10,
                            ),
                            ft.Text(
                                "To help build a connected and active "
                                "sports community by making it easier "
                                "to find sports partners and discover "
                                "sports venues.",
                                size=13,
                                color=colors["MUTED"],
                            ),
                            ft.Divider(color=colors["BORDER"]),
                            ft.Row(
                                controls=[
                                    ft.Icon(
                                        ft.Icons.VISIBILITY_OUTLINED,
                                        color=colors["GREEN"],
                                        size=23,
                                    ),
                                    ft.Text(
                                        "Our Vision",
                                        size=16,
                                        weight=ft.FontWeight.BOLD,
                                        color=colors["WHITE"],
                                    ),
                                ],
                                spacing=10,
                            ),
                            ft.Text(
                                "To encourage greater participation in "
                                "sports and make local sports opportunities "
                                "more visible throughout Camarines Sur.",
                                size=13,
                                color=colors["MUTED"],
                            ),
                        ],
                        spacing=12,
                    ),
                ),

                # COVERAGE
                section_header("Our Coverage"),

                ft.Container(
                    width=float("inf"),
                    padding=18,
                    bgcolor=colors["CARD"],
                    border=ft.Border.all(1, colors["BORDER"]),
                    border_radius=14,
                    content=ft.Row(
                        controls=[
                            ft.Icon(
                                ft.Icons.PUBLIC,
                                color=colors["GREEN"],
                                size=32,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        "Camarines Sur",
                                        size=17,
                                        weight=ft.FontWeight.BOLD,
                                        color=colors["WHITE"],
                                    ),
                                    ft.Text(
                                        "Our platform focuses on sports "
                                        "partners and sports venues within "
                                        "Camarines Sur, Philippines.",
                                        size=13,
                                        color=colors["MUTED"],
                                    ),
                                ],
                                spacing=5,
                                expand=True,
                            ),
                        ],
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                ),

                # FOOTER
                ft.Container(
                    width=float("inf"),
                    padding=15,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Column(
                        controls=[
                            ft.Text(
                                "KawatCamSur",
                                size=16,
                                weight=ft.FontWeight.BOLD,
                                color=colors["GREEN"],
                            ),
                            ft.Text(
                                "Connecting people through sports.",
                                size=12,
                                color=colors["MUTED"],
                                text_align=ft.TextAlign.CENTER,
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=5,
                    ),
                ),
            ],
            spacing=18,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
    )