
import flet as ft


# ==================================================
# KAWATCAMSUR DASHBOARD
# ==================================================

BG = "#0B1120"
CARD = "#182235"
BORDER = "#273449"
GREEN = "#84CC16"
WHITE = "#F8FAFC"
MUTED = "#94A3B8"
SIDEBAR = "#111C2F"


# ==================================================
# SAMPLE DASHBOARD DATA
# ==================================================

EVENTS = [
    {
        "title": "Community Basketball Game",
        "sport": "Basketball",
        "date": "December 12, 2026",
        "time": "4:00 PM",
        "location": "Naga City Sports Complex",
        "organizer": "Naga Sports Club",
        "icon": ft.Icons.SPORTS_BASKETBALL,
    },
    {
        "title": "Weekend Volleyball Meetup",
        "sport": "Volleyball",
        "date": "December 13, 2026",
        "time": "9:00 AM",
        "location": "UNC Sports Gym",
        "organizer": "Bicol Volleyball Community",
        "icon": ft.Icons.SPORTS_VOLLEYBALL,
    },
    {
        "title": "Friendly Football Match",
        "sport": "Football",
        "date": "December 15, 2026",
        "time": "3:30 PM",
        "location": "Pili Sports Field",
        "organizer": "Camarines Sur Football Group",
        "icon": ft.Icons.SPORTS_SOCCER,
    },
]


POSTS = [
    {
        "organizer": "Naga Sports Club",
        "category": "Sports Organizer",
        "time": "2 hours ago",
        "title": "Join our upcoming basketball community game!",
        "description": (
            "We are inviting basketball enthusiasts in Naga City "
            "to join our friendly community game. Beginners and "
            "experienced players are welcome!"
        ),
        "sport": "Basketball",
        "icon": ft.Icons.SPORTS_BASKETBALL,
    },
    {
        "organizer": "Bicol Running Community",
        "category": "Sports Community",
        "time": "5 hours ago",
        "title": "Weekend running activity is coming!",
        "description": (
            "Let's stay active together! Join our weekend running "
            "activity and meet other people who share the same "
            "interest in fitness and sports."
        ),
        "sport": "Running",
        "icon": ft.Icons.DIRECTIONS_RUN,
    },
]


VENUES = [
    {
        "name": "Naga City Sports Complex",
        "location": "Naga City",
        "sports": "Basketball, Athletics",
        "icon": ft.Icons.STADIUM,
    },
    {
        "name": "UNC Sports Gym",
        "location": "Naga City",
        "sports": "Volleyball, Basketball",
        "icon": ft.Icons.SPORTS_VOLLEYBALL,
    },
    {
        "name": "Pili Sports Field",
        "location": "Pili, Camarines Sur",
        "sports": "Football, Athletics",
        "icon": ft.Icons.SPORTS_SOCCER,
    },
]


# ==================================================
# HELPER COMPONENTS
# ==================================================

def section_title(title, subtitle=None, action_text=None, on_action=None):

    colors = {
        "title": WHITE,
        "muted": MUTED,
    }

    controls = [
        ft.Column(
            controls=[
                ft.Text(
                    title,
                    size=19,
                    weight=ft.FontWeight.BOLD,
                    color=colors["title"],
                ),

                ft.Text(
                    subtitle,
                    size=11,
                    color=colors["muted"],
                ) if subtitle else ft.Container(),
            ],
            spacing=3,
            tight=True,
        )
    ]

    if action_text:
        controls.append(
            ft.TextButton(
                text=action_text,
                style=ft.ButtonStyle(
                    color=GREEN,
                ),
                on_click=on_action,
            )
        )

    return ft.Row(
        controls=controls,
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )


def stat_card(icon, value, label):

    return ft.Container(
        padding=16,
        bgcolor=CARD,
        border=ft.Border.all(1, BORDER),
        border_radius=14,
        content=ft.Column(
            controls=[
                ft.Icon(
                    icon,
                    color=GREEN,
                    size=23,
                ),

                ft.Text(
                    value,
                    size=23,
                    weight=ft.FontWeight.BOLD,
                    color=WHITE,
                ),

                ft.Text(
                    label,
                    size=11,
                    color=MUTED,
                ),
            ],
            spacing=6,
            tight=True,
        ),
    )


def event_card(event):

    return ft.Container(
        width=290,
        padding=16,
        bgcolor=CARD,
        border=ft.Border.all(1, BORDER),
        border_radius=15,
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Container(
                            width=42,
                            height=42,
                            border_radius=11,
                            bgcolor="#263B24",
                            alignment=ft.Alignment.CENTER,
                            content=ft.Icon(
                                event["icon"],
                                color=GREEN,
                                size=23,
                            ),
                        ),

                        ft.Column(
                            controls=[
                                ft.Text(
                                    event["sport"],
                                    size=11,
                                    color=GREEN,
                                    weight=ft.FontWeight.BOLD,
                                ),
                                ft.Text(
                                    event["organizer"],
                                    size=10,
                                    color=MUTED,
                                ),
                            ],
                            spacing=3,
                            expand=True,
                        ),
                    ],
                    spacing=10,
                ),

                ft.Text(
                    event["title"],
                    size=15,
                    weight=ft.FontWeight.BOLD,
                    color=WHITE,
                ),

                ft.Divider(
                    color=BORDER,
                    height=10,
                ),

                ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.CALENDAR_MONTH_OUTLINED,
                            color=MUTED,
                            size=15,
                        ),
                        ft.Text(
                            event["date"],
                            size=11,
                            color=MUTED,
                        ),
                    ],
                    spacing=7,
                ),

                ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.ACCESS_TIME,
                            color=MUTED,
                            size=15,
                        ),
                        ft.Text(
                            event["time"],
                            size=11,
                            color=MUTED,
                        ),
                    ],
                    spacing=7,
                ),

                ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.LOCATION_ON_OUTLINED,
                            color=MUTED,
                            size=15,
                        ),
                        ft.Text(
                            event["location"],
                            size=11,
                            color=MUTED,
                            expand=True,
                        ),
                    ],
                    spacing=7,
                ),

                ft.Container(
                    height=5,
                ),

                ft.Container(
                    padding=10,
                    bgcolor="#263B24",
                    border_radius=8,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Text(
                        "Upcoming Event",
                        color=GREEN,
                        size=11,
                        weight=ft.FontWeight.BOLD,
                    ),
                ),
            ],
            spacing=9,
        ),
    )


def post_card(post):

    return ft.Container(
        padding=17,
        bgcolor=CARD,
        border=ft.Border.all(1, BORDER),
        border_radius=15,
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Container(
                            width=42,
                            height=42,
                            border_radius=50,
                            bgcolor="#263B24",
                            alignment=ft.Alignment.CENTER,
                            content=ft.Icon(
                                ft.Icons.GROUP_OUTLINED,
                                color=GREEN,
                                size=22,
                            ),
                        ),

                        ft.Column(
                            controls=[
                                ft.Text(
                                    post["organizer"],
                                    color=WHITE,
                                    size=13,
                                    weight=ft.FontWeight.BOLD,
                                ),
                                ft.Text(
                                    post["category"],
                                    color=GREEN,
                                    size=10,
                                ),
                            ],
                            spacing=2,
                            expand=True,
                        ),

                        ft.Text(
                            post["time"],
                            color=MUTED,
                            size=10,
                        ),
                    ],
                    spacing=10,
                ),

                ft.Text(
                    post["title"],
                    color=WHITE,
                    size=15,
                    weight=ft.FontWeight.BOLD,
                ),

                ft.Text(
                    post["description"],
                    color=MUTED,
                    size=12,
                ),

                ft.Row(
                    controls=[
                        ft.Container(
                            padding=ft.Padding.symmetric(
                                horizontal=10,
                                vertical=5,
                            ),
                            bgcolor="#263B24",
                            border_radius=20,
                            content=ft.Text(
                                post["sport"],
                                color=GREEN,
                                size=10,
                                weight=ft.FontWeight.BOLD,
                            ),
                        ),
                    ],
                ),
            ],
            spacing=12,
        ),
    )


def venue_card(venue):

    return ft.Container(
        width=230,
        padding=15,
        bgcolor=CARD,
        border=ft.Border.all(1, BORDER),
        border_radius=14,
        content=ft.Column(
            controls=[
                ft.Container(
                    height=75,
                    border_radius=10,
                    bgcolor="#263B24",
                    alignment=ft.Alignment.CENTER,
                    content=ft.Icon(
                        venue["icon"],
                        color=GREEN,
                        size=34,
                    ),
                ),

                ft.Text(
                    venue["name"],
                    color=WHITE,
                    size=14,
                    weight=ft.FontWeight.BOLD,
                ),

                ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.LOCATION_ON_OUTLINED,
                            color=MUTED,
                            size=14,
                        ),
                        ft.Text(
                            venue["location"],
                            color=MUTED,
                            size=11,
                        ),
                    ],
                    spacing=5,
                ),

                ft.Text(
                    venue["sports"],
                    color=GREEN,
                    size=10,
                ),
            ],
            spacing=9,
        ),
    )


# ==================================================
# MAIN DASHBOARD
# ==================================================

def build(
    current_user=None,
    on_find_partners=None,
    on_view_venues=None,
    on_recommend_venue=None,
):

    current_user = current_user or {}

    full_name = (
        current_user.get("full_name")
        or current_user.get("name")
        or "Player"
    )

    first_name = full_name.split()[0]

    # ----------------------------------------------
    # WELCOME BANNER
    # ----------------------------------------------

    welcome_banner = ft.Container(
        padding=22,
        border_radius=18,
        bgcolor="#172B25",
        border=ft.Border.all(1, "#31523A"),
        content=ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text(
                            "WELCOME TO KAWATCAMSUR",
                            size=10,
                            color=GREEN,
                            weight=ft.FontWeight.BOLD,
                        ),

                        ft.Text(
                            f"Hello, {first_name}!",
                            size=25,
                            color=WHITE,
                            weight=ft.FontWeight.BOLD,
                        ),

                        ft.Text(
                            "Find your game. Find your people.",
                            size=12,
                            color="#C1D2C5",
                        ),

                        ft.Container(height=5),

                        ft.Text(
                            "Discover sports partners, explore venues, "
                            "and connect with the sports community "
                            "across Camarines Sur.",
                            size=12,
                            color=MUTED,
                        ),
                    ],
                    spacing=7,
                    expand=True,
                ),

                ft.Container(
                    width=75,
                    height=75,
                    border_radius=18,
                    bgcolor="#263B24",
                    alignment=ft.Alignment.CENTER,
                    content=ft.Icon(
                        ft.Icons.SPORTS_BASKETBALL,
                        size=42,
                        color=GREEN,
                    ),
                ),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )

    # ----------------------------------------------
    # COMMUNITY OVERVIEW
    # ----------------------------------------------

    stats = ft.ResponsiveRow(
        controls=[
            ft.Container(
                col={"xs": 6, "sm": 4, "md": 4},
                content=stat_card(
                    ft.Icons.GROUP_OUTLINED,
                    "120+",
                    "Community Players",
                ),
            ),

            ft.Container(
                col={"xs": 6, "sm": 4, "md": 4},
                content=stat_card(
                    ft.Icons.EVENT_AVAILABLE,
                    "15+",
                    "Sports Events",
                ),
            ),

            ft.Container(
                col={"xs": 6, "sm": 4, "md": 4},
                content=stat_card(
                    ft.Icons.LOCATION_ON_OUTLINED,
                    "30+",
                    "Sports Venues",
                ),
            ),
        ],
        spacing=10,
        run_spacing=10,
    )

    # ----------------------------------------------
    # QUICK ACTIONS
    # ----------------------------------------------

    quick_actions = ft.ResponsiveRow(
        controls=[
            ft.Container(
                col={"xs": 12, "sm": 4},
                content=ft.Container(
                    padding=15,
                    bgcolor=CARD,
                    border=ft.Border.all(1, BORDER),
                    border_radius=13,
                    ink=True,
                    on_click=(
                        lambda e: on_find_partners()
                        if on_find_partners else None
                    ),
                    content=ft.Row(
                        controls=[
                            ft.Icon(
                                ft.Icons.GROUP_ADD_OUTLINED,
                                color=GREEN,
                                size=25,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        "Find Partners",
                                        color=WHITE,
                                        size=13,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    ft.Text(
                                        "Meet other players",
                                        color=MUTED,
                                        size=10,
                                    ),
                                ],
                                spacing=3,
                                expand=True,
                            ),
                            ft.Icon(
                                ft.Icons.ARROW_FORWARD_IOS,
                                color=MUTED,
                                size=13,
                            ),
                        ],
                        spacing=10,
                    ),
                ),
            ),

            ft.Container(
                col={"xs": 12, "sm": 4},
                content=ft.Container(
                    padding=15,
                    bgcolor=CARD,
                    border=ft.Border.all(1, BORDER),
                    border_radius=13,
                    ink=True,
                    on_click=(
                        lambda e: on_view_venues()
                        if on_view_venues else None
                    ),
                    content=ft.Row(
                        controls=[
                            ft.Icon(
                                ft.Icons.MAP_OUTLINED,
                                color=GREEN,
                                size=25,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        "Explore Venues",
                                        color=WHITE,
                                        size=13,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    ft.Text(
                                        "Discover sports locations",
                                        color=MUTED,
                                        size=10,
                                    ),
                                ],
                                spacing=3,
                                expand=True,
                            ),
                            ft.Icon(
                                ft.Icons.ARROW_FORWARD_IOS,
                                color=MUTED,
                                size=13,
                            ),
                        ],
                        spacing=10,
                    ),
                ),
            ),

            ft.Container(
                col={"xs": 12, "sm": 4},
                content=ft.Container(
                    padding=15,
                    bgcolor=CARD,
                    border=ft.Border.all(1, BORDER),
                    border_radius=13,
                    ink=True,
                    on_click=(
                        lambda e: on_recommend_venue()
                        if on_recommend_venue else None
                    ),
                    content=ft.Row(
                        controls=[
                            ft.Icon(
                                ft.Icons.ADD_LOCATION_ALT_OUTLINED,
                                color=GREEN,
                                size=25,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        "Recommend Venue",
                                        color=WHITE,
                                        size=13,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    ft.Text(
                                        "Share a sports location",
                                        color=MUTED,
                                        size=10,
                                    ),
                                ],
                                spacing=3,
                                expand=True,
                            ),
                            ft.Icon(
                                ft.Icons.ARROW_FORWARD_IOS,
                                color=MUTED,
                                size=13,
                            ),
                        ],
                        spacing=10,
                    ),
                ),
            ),
        ],
        spacing=10,
        run_spacing=10,
    )

    # ----------------------------------------------
    # COMMUNITY POSTS
    # ----------------------------------------------

    community_posts = ft.Column(
        controls=[
            post_card(post)
            for post in POSTS
        ],
        spacing=12,
    )

    # ----------------------------------------------
    # UPCOMING EVENTS
    # ----------------------------------------------

    upcoming_events = ft.Row(
        controls=[
            event_card(event)
            for event in EVENTS
        ],
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
    )

    # ----------------------------------------------
    # FEATURED VENUES
    # ----------------------------------------------

    featured_venues = ft.Row(
        controls=[
            venue_card(venue)
            for venue in VENUES
        ],
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
    )

    # ----------------------------------------------
    # DASHBOARD CONTENT
    # ----------------------------------------------

    return ft.Container(
        expand=True,
        bgcolor=BG,
        content=ft.Column(
            controls=[
                welcome_banner,

                section_title(
                    "Community Overview",
                    "A quick look at the KawatCamSur community.",
                ),

                stats,

                section_title(
                    "Quick Actions",
                    "What would you like to do today?",
                ),

                quick_actions,

                section_title(
                    "Community Updates",
                    "Announcements and posts from sports organizers.",
                ),

                community_posts,

                section_title(
                    "Upcoming Sports Events",
                    "Check out activities happening around Camarines Sur.",
                ),

                upcoming_events,

                section_title(
                    "Featured Sports Venues",
                    "Explore places where you can play.",
                ),

                featured_venues,

                ft.Container(
                    padding=15,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Text(
                        "KawatCamSur | Find Your Game, Find Your People",
                        color=MUTED,
                        size=10,
                        text_align=ft.TextAlign.CENTER,
                    ),
                ),
            ],
            spacing=18,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        ),
    )
