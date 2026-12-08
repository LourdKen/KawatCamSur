
import flet as ft

from app import theme
from app.auth import (
    current_user_has_permission,
    require_current_permission,
)
from app.pages import (
    dashboard,
    about,
    partner_finder,
    venues,
    venue_recommendations,
    profile,
    login,
    signup,
    admin,
)
from database import init_db


# ==================================================
# APP CONFIGURATION
# ==================================================

APP_NAME = "KawatCamSur"
APP_TAGLINE = "Find Your Game, Find Your People"

MOBILE_BREAKPOINT = 900

DARK_BG = "#0B1120"
GREEN = "#84CC16"


# ==================================================
# APPLICATION PAGES
# ==================================================

PAGES = {
    "Dashboard": dashboard.build,
    "Find Partners": partner_finder.build,
    "Sports Venues": venues.build,
    "Recommendations": venue_recommendations.build,
    "Profile": profile.build,
    "About": about.build,
    "Admin Panel": None,
}


PAGE_PERMISSIONS = {
    "Dashboard": "view_dashboard",
    "Find Partners": "find_partners",
    "Sports Venues": "view_venues",
    "Recommendations": "submit_venue",
    "Profile": "manage_own_profile",
    "About": "view_dashboard",
    "Admin Panel": "manage_users",
}


PAGE_ICONS = {
    "Dashboard": ft.Icons.DASHBOARD_OUTLINED,
    "Find Partners": ft.Icons.GROUP_OUTLINED,
    "Sports Venues": ft.Icons.MAP_OUTLINED,
    "Recommendations": ft.Icons.RECOMMEND,
    "Profile": ft.Icons.PERSON_OUTLINE,
    "About": ft.Icons.INFO_OUTLINE,
    "Admin Panel": ft.Icons.ADMIN_PANEL_SETTINGS,
}


MOBILE_LABELS = {
    "Dashboard": "Home",
    "Find Partners": "Partners",
    "Sports Venues": "Venues",
    "Recommendations": "Recommend",
    "Profile": "Profile",
    "About": "About",
    "Admin Panel": "Admin",
}


# ==================================================
# MAIN APPLICATION
# ==================================================

def main(page: ft.Page):

    # ----------------------------------------------
    # INITIAL SETTINGS
    # ----------------------------------------------

    page.title = APP_NAME
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 0
    page.spacing = 0
    page.bgcolor = DARK_BG

    current_page = "Dashboard"
    app_started = False
    current_user = None
    is_mobile = False

    # ----------------------------------------------
    # SAMPLE NOTIFICATIONS
    # ----------------------------------------------
    # Temporary data only.
    # These will later be replaced with database data.

    notifications = [
        {
            "id": 1,
            "name": "Alex Santos",
            "message": "Alex wants to connect with you.",
            "time": "Just now",
            "status": "pending",
            "unread": True,
        },
        {
            "id": 2,
            "name": "Jamie Reyes",
            "message": "Jamie wants to connect with you.",
            "time": "10 minutes ago",
            "status": "pending",
            "unread": True,
        },
    ]

    # ----------------------------------------------
    # NOTIFICATION HELPERS
    # ----------------------------------------------

    def get_pending_count():

        return sum(
            1
            for item in notifications
            if item["status"] == "pending"
        )

    def handle_notification(notification_id, action):

        for item in notifications:
            if item["id"] == notification_id:
                item["status"] = action
                item["unread"] = False
                break

        page.pop_dialog()
        open_notifications()

    def make_notification_item(item):

        colors = theme.get_colors()

        if item["status"] == "pending":
            status_text = "Pending request"
            status_color = colors["GREEN"]

            actions = [
                ft.TextButton(
                    "Accept",
                    style=ft.ButtonStyle(
                        color=colors["GREEN"],
                    ),
                    on_click=lambda e, item_id=item["id"]: (
                        handle_notification(item_id, "accepted")
                    ),
                ),
                ft.TextButton(
                    "Decline",
                    style=ft.ButtonStyle(
                        color=ft.Colors.RED_400,
                    ),
                    on_click=lambda e, item_id=item["id"]: (
                        handle_notification(item_id, "declined")
                    ),
                ),
            ]

        elif item["status"] == "accepted":
            status_text = "Request accepted"
            status_color = colors["GREEN"]
            actions = []

        else:
            status_text = "Request declined"
            status_color = colors["MUTED"]
            actions = []

        return ft.Container(
            padding=14,
            bgcolor=colors["SIDEBAR"],
            border=ft.Border.all(1, colors["BORDER"]),
            border_radius=12,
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
                                    ft.Icons.PERSON_OUTLINE,
                                    color=colors["GREEN"],
                                    size=23,
                                ),
                            ),

                            ft.Column(
                                controls=[
                                    ft.Text(
                                        item["name"],
                                        size=13,
                                        color=colors["WHITE"],
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    ft.Text(
                                        item["time"],
                                        size=10,
                                        color=colors["MUTED"],
                                    ),
                                ],
                                spacing=3,
                                expand=True,
                            ),

                            ft.Container(
                                width=8,
                                height=8,
                                border_radius=50,
                                bgcolor=(
                                    colors["GREEN"]
                                    if item["unread"]
                                    else None
                                ),
                            ),
                        ],
                        spacing=10,
                    ),

                    ft.Text(
                        item["message"],
                        size=12,
                        color=colors["MUTED"],
                    ),

                    ft.Text(
                        status_text,
                        size=11,
                        color=status_color,
                        weight=ft.FontWeight.BOLD,
                    ),

                    ft.Row(
                        controls=actions,
                        alignment=ft.MainAxisAlignment.END,
                    ) if actions else ft.Container(),
                ],
                spacing=8,
            ),
        )

    def open_notifications(e=None):

        colors = theme.get_colors()

        # Opening the panel marks notifications as read.
        for item in notifications:
            item["unread"] = False

        notification_items = [
            make_notification_item(item)
            for item in notifications
        ]

        if not notification_items:
            notification_items = [
                ft.Container(
                    padding=25,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Column(
                        controls=[
                            ft.Icon(
                                ft.Icons.NOTIFICATIONS_NONE,
                                size=35,
                                color=colors["MUTED"],
                            ),
                            ft.Text(
                                "No notifications yet.",
                                color=colors["MUTED"],
                                size=13,
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10,
                    ),
                )
            ]

        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.NOTIFICATIONS_OUTLINED,
                            color=colors["GREEN"],
                        ),
                        ft.Text(
                            "Notifications",
                            color=colors["WHITE"],
                            weight=ft.FontWeight.BOLD,
                        ),
                    ],
                    spacing=10,
                ),
                content=ft.Container(
                    width=380,
                    content=ft.Column(
                        controls=notification_items,
                        spacing=10,
                        scroll=ft.ScrollMode.AUTO,
                        tight=True,
                    ),
                ),
                actions=[
                    ft.TextButton(
                        "Close",
                        on_click=lambda e: page.pop_dialog(),
                    ),
                ],
                bgcolor=colors["CARD"],
            )
        )

        page.update()

    def make_notification_button():

        colors = theme.get_colors()
        pending_count = get_pending_count()

        return ft.Row(
            controls=[
                ft.IconButton(
                    icon=ft.Icons.NOTIFICATIONS_OUTLINED,
                    icon_color=colors["WHITE"],
                    icon_size=22,
                    tooltip="Notifications",
                    on_click=open_notifications,
                ),

                ft.Container(
                    width=19,
                    height=19,
                    border_radius=50,
                    bgcolor=ft.Colors.RED_500,
                    alignment=ft.Alignment.CENTER,
                    visible=pending_count > 0,
                    content=ft.Text(
                        str(pending_count),
                        size=10,
                        color=ft.Colors.WHITE,
                        weight=ft.FontWeight.BOLD,
                    ),
                ),
            ],
            spacing=0,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    # ----------------------------------------------
    # RESPONSIVE CONTENT PADDING
    # ----------------------------------------------

    def get_content_padding():

        width = page.width or 800

        if width < 500:
            return 10
        elif width < MOBILE_BREAKPOINT:
            return 15
        else:
            return 22

    # ----------------------------------------------
    # MAIN UI CONTAINERS
    # ----------------------------------------------

    content_area = ft.Container(
        expand=True,
        padding=15,
        bgcolor=DARK_BG,
    )

    sidebar = ft.Container(
        width=245,
        padding=20,
    )

    mobile_header = ft.Container(
        width=float("inf"),
        padding=ft.Padding.only(
            left=15,
            right=10,
            top=8,
            bottom=6,
        ),
        bgcolor=DARK_BG,
        visible=False,
    )

    mobile_nav = ft.Container(
        padding=ft.Padding.symmetric(
            horizontal=5,
            vertical=5,
        ),
    )

    # ----------------------------------------------
    # THEME MANAGEMENT
    # ----------------------------------------------

    def toggle_theme(e):

        new_theme = (
            "light"
            if theme.current_theme == "dark"
            else "dark"
        )

        theme.set_theme(new_theme)

        page.theme_mode = (
            ft.ThemeMode.LIGHT
            if new_theme == "light"
            else ft.ThemeMode.DARK
        )

        refresh_page()

    def make_theme_button():

        colors = theme.get_colors()

        return ft.IconButton(
            icon=(
                ft.Icons.LIGHT_MODE
                if theme.current_theme == "dark"
                else ft.Icons.DARK_MODE
            ),
            icon_color=colors["GREEN"],
            icon_size=22,
            tooltip="Switch Light/Dark Mode",
            on_click=toggle_theme,
        )

    # ----------------------------------------------
    # LOGOUT BUTTON
    # ----------------------------------------------

    def open_logout_dialog(e):

        colors = theme.get_colors()

        def close_dialog(ev):
            page.pop_dialog()

        def confirm_logout(ev):
            page.pop_dialog()
            show_login()

        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text(
                    "Log Out?",
                    color=colors["WHITE"],
                    weight=ft.FontWeight.BOLD,
                ),
                content=ft.Text(
                    "Are you sure you want to log out?",
                    color=colors["MUTED"],
                ),
                actions=[
                    ft.TextButton(
                        "No",
                        on_click=close_dialog,
                    ),
                    ft.TextButton(
                        "Yes",
                        on_click=confirm_logout,
                    ),
                ],
                actions_alignment=ft.MainAxisAlignment.CENTER,
                bgcolor=colors["CARD"],
            )
        )

    def make_logout_button():

        return ft.IconButton(
            icon=ft.Icons.LOGOUT,
            icon_color=ft.Colors.RED_400,
            icon_size=22,
            tooltip="Log Out",
            on_click=open_logout_dialog,
        )

    # ----------------------------------------------
    # BRAND
    # ----------------------------------------------

    def make_brand(name_size, logo_size):

        colors = theme.get_colors()

        logo_file = "logo.png"

        return ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Image(
                            src=logo_file,
                            width=logo_size,
                            height=logo_size,
                            fit=ft.BoxFit.CONTAIN,
                        ),
                        ft.Text(
                            APP_NAME,
                            size=name_size,
                            weight=ft.FontWeight.BOLD,
                            color=colors["GREEN"],
                        ),
                    ],
                    spacing=10,
                    tight=True,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),

                ft.Text(
                    APP_TAGLINE,
                    size=10,
                    color=colors["MUTED"],
                    weight=ft.FontWeight.W_500,
                ),
            ],
            spacing=2,
            tight=True,
        )

    # ----------------------------------------------
    # MOBILE AND TABLET HEADER
    # ----------------------------------------------

    def update_mobile_header():

        colors = theme.get_colors()

        mobile_header.bgcolor = colors["BG"]
        mobile_header.border = None

        mobile_header.content = ft.Row(
            controls=[
                make_brand(
                    name_size=21,
                    logo_size=34,
                ),

                ft.Container(expand=True),

                make_notification_button(),
                make_theme_button(),
                make_logout_button(),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    # ----------------------------------------------
    # PAGE HEADER AND CONTENT
    # ----------------------------------------------

    def build_page_content(name):

        colors = theme.get_colors()

        if name == "Admin Panel":

            page_content = admin.build(page)

        elif name == "Dashboard":

            page_content = dashboard.build(
                current_user=current_user,
            )

        elif name == "Profile":

            page_content = profile.build(
                user_id=(current_user or {}).get("user_id"),
                acting_user_id=(current_user or {}).get("user_id"),
                email=(current_user or {}).get("email", ""),
                full_name=(current_user or {}).get("full_name", ""),
                on_logout=show_login,
                on_profile_saved=lambda: navigate("Find Partners"),
            )

        elif name == "Find Partners":

            page_content = partner_finder.build(
                current_user_id=(current_user or {}).get("user_id")
            )

        else:

            page_content = PAGES[name]()

        return ft.Container(
            expand=True,
            bgcolor=colors["BG"],
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Container(expand=True),
                            make_notification_button(),
                            make_theme_button(),
                            make_logout_button(),
                        ],
                        alignment=ft.MainAxisAlignment.END,
                        visible=not is_mobile,
                    ),

                    ft.Container(
                        expand=True,
                        content=page_content,
                    ),
                ],
                spacing=5,
                expand=True,
            ),
        )

    # ----------------------------------------------
    # DESKTOP SIDEBAR
    # ----------------------------------------------

    def make_sidebar_item(name):

        colors = theme.get_colors()
        active = name == current_page

        return ft.Container(
            padding=ft.Padding.symmetric(
                horizontal=14,
                vertical=13,
            ),
            border_radius=12,
            bgcolor=(
                colors["ACTIVE_BG"]
                if active
                else None
            ),
            on_click=lambda e: navigate(name),
            ink=True,
            content=ft.Row(
                controls=[
                    ft.Icon(
                        PAGE_ICONS[name],
                        color=(
                            colors["GREEN"]
                            if active
                            else colors["MUTED"]
                        ),
                        size=20,
                    ),

                    ft.Text(
                        name,
                        color=(
                            colors["WHITE"]
                            if active
                            else colors["MUTED"]
                        ),
                        size=14,
                        weight=(
                            ft.FontWeight.BOLD
                            if active
                            else None
                        ),
                    ),
                ],
                spacing=12,
            ),
        )

    def update_sidebar():

        colors = theme.get_colors()

        sidebar.bgcolor = colors["SIDEBAR"]

        sidebar.content = ft.Column(
            controls=[
                ft.Container(
                    padding=ft.Padding.only(
                        top=8,
                        bottom=8,
                    ),
                    content=make_brand(
                        name_size=23,
                        logo_size=38,
                    ),
                ),

                ft.Divider(
                    color=colors["BORDER"],
                    height=25,
                ),

                ft.Text(
                    "MENU",
                    size=10,
                    color=colors["MUTED"],
                    weight=ft.FontWeight.BOLD,
                ),

                *[
                    make_sidebar_item(name)
                    for name in PAGES
                    if current_user_has_permission(
                        page,
                        PAGE_PERMISSIONS[name],
                    )
                ],

                ft.Container(expand=True),

                ft.Divider(
                    color=colors["BORDER"],
                ),

                ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.LOCATION_ON_OUTLINED,
                            color=colors["GREEN"],
                            size=17,
                        ),

                        ft.Text(
                            "Camarines Sur, PH",
                            size=12,
                            color=colors["MUTED"],
                        ),
                    ],
                    spacing=8,
                ),
            ],
            spacing=10,
            expand=True,
        )

    # ----------------------------------------------
    # MOBILE AND TABLET BOTTOM NAVIGATION
    # ----------------------------------------------

    def make_mobile_item(name):

        colors = theme.get_colors()
        active = name == current_page

        return ft.Container(
            expand=True,
            padding=ft.Padding.symmetric(
                vertical=8,
                horizontal=1,
            ),
            alignment=ft.Alignment.CENTER,
            bgcolor=(
                colors["ACTIVE_BG"]
                if active
                else None
            ),
            border_radius=10,
            on_click=lambda e: navigate(name),
            ink=True,
            content=ft.Column(
                controls=[
                    ft.Icon(
                        PAGE_ICONS[name],
                        color=(
                            colors["GREEN"]
                            if active
                            else colors["MUTED"]
                        ),
                        size=19,
                    ),

                    ft.Text(
                        MOBILE_LABELS[name],
                        size=9,
                        color=(
                            colors["WHITE"]
                            if active
                            else colors["MUTED"]
                        ),
                        text_align=ft.TextAlign.CENTER,
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=4,
                tight=True,
            ),
        )

    def update_mobile_navigation():

        colors = theme.get_colors()

        mobile_nav.bgcolor = colors["SIDEBAR"]

        mobile_nav.border = ft.Border.only(
            top=ft.BorderSide(
                1,
                colors["BORDER"],
            )
        )

        mobile_nav.content = ft.Row(
            controls=[
                make_mobile_item(name)
                for name in PAGES
                if current_user_has_permission(
                    page,
                    PAGE_PERMISSIONS[name],
                )
            ],
            spacing=2,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    # ----------------------------------------------
    # NAVIGATION REFRESH
    # ----------------------------------------------

    def update_navigation():

        update_sidebar()
        update_mobile_header()
        update_mobile_navigation()

    def refresh_page():

        colors = theme.get_colors()

        content_area.bgcolor = colors["BG"]
        content_area.padding = get_content_padding()

        content_area.content = build_page_content(
            current_page
        )

        update_navigation()

        page.update()

    def navigate(name):

        nonlocal current_page

        if name not in PAGES:
            return

        permission = PAGE_PERMISSIONS.get(name)

        try:
            require_current_permission(
                page,
                permission,
            )
        except PermissionError:
            return

        current_page = name

        refresh_page()

    # ----------------------------------------------
    # RESPONSIVE LAYOUT
    # ----------------------------------------------

    main_row = ft.Row(
        controls=[
            sidebar,
            content_area,
        ],
        spacing=0,
        expand=True,
    )

    root = ft.Column(
        controls=[
            mobile_header,
            main_row,
            mobile_nav,
        ],
        spacing=0,
        expand=True,
    )

    def update_layout(e=None):

        nonlocal is_mobile

        if not app_started:
            return

        width = page.width or 800

        new_mobile_state = width < MOBILE_BREAKPOINT

        content_area.padding = get_content_padding()

        if new_mobile_state != is_mobile:

            is_mobile = new_mobile_state

            sidebar.visible = not is_mobile
            mobile_header.visible = is_mobile
            mobile_nav.visible = is_mobile

            refresh_page()

        else:

            page.update()

    # ----------------------------------------------
    # LOGIN AND SIGNUP SCREENS
    # ----------------------------------------------

    def show_login(e=None):

        nonlocal current_user
        nonlocal current_page
        nonlocal app_started

        current_user = None
        current_page = "Dashboard"
        app_started = False

        page.data = None

        page.theme_mode = ft.ThemeMode.DARK
        page.bgcolor = DARK_BG
        page.padding = 0

        page.clean()

        page.add(
            login.build(
                on_signup=show_signup,
                on_success=handle_login_success,
            )
        )

        page.update()

    def show_signup(e=None):

        page.theme_mode = ft.ThemeMode.DARK
        page.bgcolor = DARK_BG
        page.padding = 0

        page.clean()

        page.add(
            signup.build(
                on_login=show_login
            )
        )

        page.update()

    # ----------------------------------------------
    # LOGIN SUCCESS
    # ----------------------------------------------

    def handle_login_success(user):

        nonlocal current_user
        nonlocal current_page

        current_user = user
        current_page = "Profile"

        page.data = {
            "user": user
        }

        show_app()

    # ----------------------------------------------
    # OPEN MAIN APPLICATION
    # ----------------------------------------------

    def show_app():

        nonlocal app_started
        nonlocal is_mobile

        app_started = True

        page.padding = 0
        page.spacing = 0
        page.bgcolor = theme.get_colors()["BG"]

        width = page.width or 800

        is_mobile = width < MOBILE_BREAKPOINT

        content_area.padding = get_content_padding()

        page.clean()

        page.add(root)

        sidebar.visible = not is_mobile
        mobile_header.visible = is_mobile
        mobile_nav.visible = is_mobile

        refresh_page()

    # ----------------------------------------------
    # APPLICATION STARTUP
    # ----------------------------------------------

    page.on_resize = update_layout

    show_login()


# ==================================================
# RUN APPLICATION
# ==================================================

init_db()

ft.run(
    main,
    assets_dir="assets",
)
