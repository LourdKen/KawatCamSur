import flet as ft

from app import theme
from app.viewmodels.dashboard_viewmodel import DashboardViewModel

# ==================================================
# KAWATCAMSUR DASHBOARD
# ==================================================

def get_theme_colors():
    return theme.get_colors()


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

SAMPLE_VENUES = [
    {
        "name": "Naga City Sports Complex",
        "location": "Naga City",
        "sports": "Basketball, Athletics",
        "icon": ft.Icons.STADIUM,
    },
    {
        "name": "UNC Sports Gym",
        "location": "Naga City",
        "sports": "Basketball, Volleyball",
        "icon": ft.Icons.SPORTS_BASKETBALL,
    },
    {
        "name": "Pili Sports Field",
        "location": "Pili, Camarines Sur",
        "sports": "Football, Athletics",
        "icon": ft.Icons.SPORTS_SOCCER,
    },
    {
        "name": "Camarines Sur Sports Complex",
        "location": "Pili, Camarines Sur",
        "sports": "Multiple Sports",
        "icon": ft.Icons.SPORTS,
    },
]


# ==================================================
# HELPER COMPONENTS
# ==================================================

def section_title(title, subtitle=None, action_text=None, on_action=None):

    colors = get_theme_colors()

    controls = [
        ft.Column(
            controls=[
                ft.Text(
                    title,
                    size=19,
                    weight=ft.FontWeight.BOLD,
                    color=colors["WHITE"],
                ),

                ft.Text(
                    subtitle,
                    size=11,
                    color=colors["MUTED"],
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
                    color=colors["GREEN"],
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

    colors = get_theme_colors()

    return ft.Container(
        padding=16,
        bgcolor=colors["CARD"],
        border=ft.Border.all(1, colors["BORDER"]),
        border_radius=14,
        content=ft.Column(
            controls=[
                ft.Icon(
                    icon,
                    color=colors["GREEN"],
                    size=23,
                ),

                ft.Text(
                    value,
                    size=23,
                    weight=ft.FontWeight.BOLD,
                    color=colors["WHITE"],
                ),

                ft.Text(
                    label,
                    size=11,
                    color=colors["MUTED"],
                ),
            ],
            spacing=6,
            tight=True,
        ),
    )


def event_card(event):

    colors = get_theme_colors()

    return ft.Container(
        width=290,
        padding=16,
        bgcolor=colors["CARD"],
        border=ft.Border.all(1, colors["BORDER"]),
        border_radius=15,
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Container(
                            width=42,
                            height=42,
                            border_radius=11,
                            bgcolor=colors["ACTIVE_BG"],
                            alignment=ft.Alignment.CENTER,
                            content=ft.Icon(
                                event["icon"],
                                color=colors["GREEN"],
                                size=23,
                            ),
                        ),

                        ft.Column(
                            controls=[
                                ft.Text(
                                    event["sport"],
                                    size=11,
                                    color=colors["GREEN"],
                                    weight=ft.FontWeight.BOLD,
                                ),
                                ft.Text(
                                    event["organizer"],
                                    size=10,
                                    color=colors["MUTED"],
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
                    color=colors["WHITE"],
                ),

                ft.Divider(
                    color=colors["BORDER"],
                    height=10,
                ),

                ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.CALENDAR_MONTH_OUTLINED,
                            color=colors["MUTED"],
                            size=15,
                        ),
                        ft.Text(
                            event["date"],
                            size=11,
                            color=colors["MUTED"],
                        ),
                    ],
                    spacing=7,
                ),

                ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.ACCESS_TIME,
                            color=colors["MUTED"],
                            size=15,
                        ),
                        ft.Text(
                            event["time"],
                            size=11,
                            color=colors["MUTED"],
                        ),
                    ],
                    spacing=7,
                ),

                ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.LOCATION_ON_OUTLINED,
                            color=colors["MUTED"],
                            size=15,
                        ),
                        ft.Text(
                            event["location"],
                            size=11,
                            color=colors["MUTED"],
                            expand=True,
                        ),
                    ],
                    spacing=7,
                ),

                ft.Container(height=5),

                ft.Container(
                    padding=10,
                    bgcolor=colors["ACTIVE_BG"],
                    border_radius=8,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Text(
                        "Upcoming Event",
                        color=colors["GREEN"],
                        size=11,
                        weight=ft.FontWeight.BOLD,
                    ),
                ),
            ],
            spacing=9,
        ),
    )


def post_card(post):

    colors = get_theme_colors()

    return ft.Container(
        padding=17,
        bgcolor=colors["CARD"],
        border=ft.Border.all(1, colors["BORDER"]),
        border_radius=15,
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Container(
                            width=42,
                            height=42,
                            border_radius=50,
                            bgcolor=colors["ACTIVE_BG"],
                            alignment=ft.Alignment.CENTER,
                            content=ft.Icon(
                                ft.Icons.GROUP_OUTLINED,
                                color=colors["GREEN"],
                                size=22,
                            ),
                        ),

                        ft.Column(
                            controls=[
                                ft.Text(
                                    post["organizer"],
                                    color=colors["WHITE"],
                                    size=13,
                                    weight=ft.FontWeight.BOLD,
                                ),
                                ft.Text(
                                    post["category"],
                                    color=colors["GREEN"],
                                    size=10,
                                ),
                            ],
                            spacing=2,
                            expand=True,
                        ),

                        ft.Text(
                            post["time"],
                            color=colors["MUTED"],
                            size=10,
                        ),
                    ],
                    spacing=10,
                ),

                ft.Text(
                    post["title"],
                    color=colors["WHITE"],
                    size=15,
                    weight=ft.FontWeight.BOLD,
                ),

                ft.Text(
                    post["description"],
                    color=colors["MUTED"],
                    size=12,
                ),

                ft.Row(
                    controls=[
                        ft.Container(
                            padding=ft.Padding.symmetric(
                                horizontal=10,
                                vertical=5,
                            ),
                            bgcolor=colors["ACTIVE_BG"],
                            border_radius=20,
                            content=ft.Text(
                                post["sport"],
                                color=colors["GREEN"],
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

    colors = get_theme_colors()

    return ft.Container(
        width=230,
        padding=15,
        bgcolor=colors["CARD"],
        border=ft.Border.all(1, colors["BORDER"]),
        border_radius=14,
        content=ft.Column(
            controls=[
                ft.Container(
                    height=75,
                    border_radius=10,
                    bgcolor=colors["ACTIVE_BG"],
                    alignment=ft.Alignment.CENTER,
                    content=ft.Icon(
                        venue["icon"],
                        color=colors["GREEN"],
                        size=34,
                    ),
                ),

                ft.Text(
                    venue["name"],
                    color=colors["WHITE"],
                    size=14,
                    weight=ft.FontWeight.BOLD,
                ),

                ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.LOCATION_ON_OUTLINED,
                            color=colors["MUTED"],
                            size=14,
                        ),
                        ft.Text(
                            venue["location"],
                            color=colors["MUTED"],
                            size=11,
                        ),
                    ],
                    spacing=5,
                ),

                ft.Text(
                    venue["sports"],
                    color=colors["GREEN"],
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

    colors = get_theme_colors()

    BG = colors["BG"]
    CARD = colors["CARD"]
    BORDER = colors["BORDER"]
    GREEN = colors["GREEN"]
    WHITE = colors["WHITE"]
    MUTED = colors["MUTED"]

    # ----------------------------------------------
    # DATABASE DATA
    # ----------------------------------------------

    dashboard_viewmodel = DashboardViewModel()
    dashboard_data = dashboard_viewmodel.get_dashboard_data()

    dashboard_stats = dashboard_data["stats"]
    database_posts = dashboard_data["posts"]
    database_venues = dashboard_data["venues"]
    database_events = dashboard_data.get("sports_events", [])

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
        bgcolor=colors["ACTIVE_BG"],
        border=ft.Border.all(1, BORDER),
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
                            color=MUTED,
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
                    bgcolor=colors["CARD"],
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
                    str(dashboard_stats["total_users"]),
                    "Registered Players",
                ),
            ),

            ft.Container(
                col={"xs": 6, "sm": 4, "md": 4},
                content=stat_card(
                    ft.Icons.EVENT_AVAILABLE,
                    str(dashboard_stats["open_posts"]),
                    "Open Partner Posts",
                ),
            ),

            ft.Container(
                col={"xs": 6, "sm": 4, "md": 4},
                content=stat_card(
                    ft.Icons.LOCATION_ON_OUTLINED,
                    str(dashboard_stats["approved_venues"] + len(SAMPLE_VENUES)),
                    "Approved Sports Venues",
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

    database_post_cards = []

    for post in database_posts:
        database_post_cards.append(
            post_card({
                "organizer": post.get("posted_by") or "KawatCamSur Member",
                "category": "Community Post",
                "time": post.get("scheduled_at") or "Schedule not specified",
                "title": f"Looking for {post.get('sport') or 'sports'} partners",
                "description": (
                    post.get("description")
                    or "Looking for fellow players to join this activity."
                ),
                "sport": post.get("sport") or "Sports",
                "icon": ft.Icons.GROUP_OUTLINED,
            })
        )

    community_posts = ft.Column(
        controls=database_post_cards if database_post_cards else [
            ft.Text(
                "No open partner posts yet.",
                color=MUTED,
                size=12,
            )
        ],
        spacing=12,
    )

    # ----------------------------------------------
    # UPCOMING EVENTS
    # ----------------------------------------------

    upcoming_events = ft.Row(
        controls=[
            event_card({
                "title": event["title"],
                "sport": event["sport"],
                "organizer": event["organizer_name"],
                "date": event["event_date"],
                "time": (
                    f'{event["start_time"]} - {event["end_time"]}'
                    if event.get("end_time")
                    else event["start_time"]
                ),
                "location": event["location"],
                "icon": ft.Icons.EVENT,
            })
            for event in database_events
        ] or [
            ft.Container(
                padding=16,
                bgcolor=get_theme_colors()["CARD"],
                border_radius=12,
                content=ft.Text(
                    "No published sports events yet.",
                    color=get_theme_colors()["MUTED"],
                ),
            )
        ],
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
    )

    # ----------------------------------------------
    # FEATURED VENUES
    # ----------------------------------------------

    all_venues = SAMPLE_VENUES.copy()

    for venue in database_venues:
        all_venues.append({
            "name": venue.get("name") or "Unnamed Venue",
            "location": (
                venue.get("municipality")
                or "Location not specified"
            ),
            "sports": (
                venue.get("sports")
                or "Sports not specified"
            ),
            "icon": ft.Icons.STADIUM,
        })

    featured_venues = ft.Row(
        controls=[
            venue_card(venue)
            for venue in all_venues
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

