
import sqlite3

import flet as ft

from app import theme
from app.auth import (
    current_user_has_permission,
    require_current_permission,
)
from app.pages import (
    about,
    admin,
    auditor,
    dashboard,
    login,
    partner_finder,
    profile,
    signup,
    sports_events,
    venue_recommendations,
    venues,
)
from database import (
    create_user_session,
    get_user,
    get_user_sports,
    init_db,
    list_received_connection_requests,
    list_sent_connection_updates,
    mark_connection_requests_read,
    mark_sent_connection_updates_read,
    respond_to_connection_request,
    revoke_session_token,
)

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
    "Audit History": auditor.build,
    "Sports Events": sports_events.build,
}

PAGE_PERMISSIONS = {
    "Dashboard": "view_dashboard",
    "Find Partners": "find_partners",
    "Sports Venues": "view_venues",
    "Recommendations": "submit_venue",
    "Profile": "manage_own_profile",
    "About": "view_dashboard",
    "Admin Panel": "manage_users",
    "Audit History": "view_audit_logs",
    "Sports Events": "view_sports_events",
}

PAGE_ICONS = {
    "Dashboard": ft.Icons.DASHBOARD_OUTLINED,
    "Find Partners": ft.Icons.GROUP_OUTLINED,
    "Sports Venues": ft.Icons.MAP_OUTLINED,
    "Recommendations": ft.Icons.RECOMMEND,
    "Profile": ft.Icons.PERSON_OUTLINE,
    "About": ft.Icons.INFO_OUTLINE,
    "Admin Panel": ft.Icons.ADMIN_PANEL_SETTINGS,
    "Audit History": ft.Icons.HISTORY,
    "Sports Events": ft.Icons.EVENT,
}

MOBILE_LABELS = {
    "Dashboard": "Home",
    "Find Partners": "Partners",
    "Sports Venues": "Venues",
    "Recommendations": "Recommend",
    "Profile": "Profile",
    "About": "About",
    "Admin Panel": "Admin",
    "Audit History": "Audit",
    "Sports Events": "Events",
}


# ==================================================
# PROFILE COMPLETION CHECK
# ==================================================

def is_profile_complete(user_id):
    """Check whether a user has completed the required profile fields."""

    if user_id is None:
        return False

    try:
        user = get_user(user_id)

        if not user:
            return False

        user = dict(user)

        full_name = str(
            user.get("full_name") or ""
        ).strip()

        municipality = str(
            user.get("municipality") or ""
        ).strip()

        if not full_name or not municipality:
            return False

        sports = get_user_sports(user_id)

        if not sports:
            return False

        sports = [dict(item) for item in sports]

        has_skill_level = any(
            str(item.get("skill_level") or "").strip()
            for item in sports
        )

        return has_skill_level

    except sqlite3.Error as error:
        print("Unable to check profile completion:", error)
        return False


# ==================================================
# MAIN APPLICATION
# ==================================================

def main(page: ft.Page):

    page.title = APP_NAME
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 0
    page.spacing = 0
    page.bgcolor = DARK_BG

    current_page = "Dashboard"
    app_started = False
    current_user = None
    is_mobile = False

    # ==================================================
    # USER HELPERS
    # ==================================================

    def get_current_user_id():

        if not current_user:
            return None

        return current_user.get("user_id")

    # ==================================================
    # NOTIFICATION DATABASE HELPERS
    # ==================================================

    def get_received_notifications():

        user_id = get_current_user_id()

        if user_id is None:
            return []

        try:
            requests = list_received_connection_requests(user_id)

            return [
                {
                    **dict(item),
                    "notification_type": "incoming",
                }
                for item in requests
            ]

        except sqlite3.Error as error:
            print("Unable to load incoming notifications:", error)
            return []

    def get_sent_notifications():

        user_id = get_current_user_id()

        if user_id is None:
            return []

        try:
            updates = list_sent_connection_updates(user_id)

            return [
                {
                    **dict(item),
                    "notification_type": "outgoing",
                }
                for item in updates
            ]

        except sqlite3.Error as error:
            print("Unable to load response notifications:", error)
            return []

    def get_all_notifications():

        return (
            get_received_notifications()
            + get_sent_notifications()
        )

    def get_pending_count():

        notifications = get_all_notifications()

        unread_incoming = sum(
            1
            for item in notifications
            if item.get("notification_type") == "incoming"
            and item.get("status") == "pending"
            and not item.get("is_read", 0)
        )

        unread_responses = sum(
            1
            for item in notifications
            if item.get("notification_type") == "outgoing"
            and not item.get("sender_is_read", 0)
        )

        return unread_incoming + unread_responses

    def mark_response_notifications_read():

        user_id = get_current_user_id()

        if user_id is None:
            return

        mark_sent_connection_updates_read(user_id)

    # ==================================================
    # HANDLE ACCEPT / DECLINE
    # ==================================================

    def handle_notification(request_id, action):

        user_id = get_current_user_id()

        if user_id is None:
            return

        try:
            respond_to_connection_request(
                authenticated_receiver_id=user_id,
                request_id=request_id,
                decision=action,
            )

            print(
                f"Connection request {request_id} "
                f"was {action}."
            )

            open_notifications()

        except (ValueError, PermissionError) as error:

            print("Notification response error:", error)

            colors = theme.get_colors()

            page.show_dialog(
                ft.AlertDialog(
                    modal=True,
                    title=ft.Text(
                        "Unable to process request",
                        color=colors["WHITE"],
                    ),
                    content=ft.Text(
                        str(error),
                        color=colors["MUTED"],
                    ),
                    actions=[
                        ft.TextButton(
                            "OK",
                            on_click=lambda e: page.pop_dialog(),
                        )
                    ],
                    bgcolor=colors["CARD"],
                )
            )

        except sqlite3.Error as error:
            print("Unexpected notification error:", error)

    # ==================================================
    # NOTIFICATION ITEM
    # ==================================================

    def make_notification_item(item):

        colors = theme.get_colors()

        status = item.get("status", "pending")
        notification_type = item.get("notification_type")

        request_id = item.get("request_id")
        created_at = item.get("created_at", "")

        if notification_type == "incoming":

            sender_name = (
                item.get("full_name")
                or item.get("sender_name")
                or "Unknown user"
            )

            is_unread = not item.get("is_read", 0)

            if status == "pending":

                title = "New connection request"
                message = f"{sender_name} wants to connect with you."
                status_text = "Waiting for your response"
                status_color = colors["GREEN"]

                actions = [
                    ft.TextButton(
                        "Accept",
                        style=ft.ButtonStyle(
                            color=colors["GREEN"],
                        ),
                        on_click=lambda e, rid=request_id: (
                            handle_notification(rid, "accepted")
                        ),
                    ),
                    ft.TextButton(
                        "Decline",
                        style=ft.ButtonStyle(
                            color=ft.Colors.RED_400,
                        ),
                        on_click=lambda e, rid=request_id: (
                            handle_notification(rid, "declined")
                        ),
                    ),
                ]

            elif status == "accepted":

                title = "Connection accepted"
                message = f"You are now connected with {sender_name}."
                status_text = "Accepted"
                status_color = colors["GREEN"]
                actions = []

            else:

                title = "Connection request declined"
                message = f"You declined {sender_name}'s request."
                status_text = "Declined"
                status_color = colors["MUTED"]
                actions = []

        else:

            receiver_name = (
                item.get("receiver_name")
                or "Unknown user"
            )

            is_unread = not item.get("sender_is_read", 0)

            if status == "accepted":

                title = "Your request was accepted!"
                message = (
                    f"{receiver_name} accepted your connection request. "
                    "You are now connected!"
                )
                status_text = "Accepted"
                status_color = colors["GREEN"]

            else:

                title = "Your request was declined"
                message = (
                    f"{receiver_name} declined your connection request."
                )
                status_text = "Declined"
                status_color = ft.Colors.RED_400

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
                                        title,
                                        size=13,
                                        color=colors["WHITE"],
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    ft.Text(
                                        str(created_at),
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
                                    if is_unread
                                    else None
                                ),
                            ),
                        ],
                        spacing=10,
                    ),

                    ft.Text(
                        message,
                        size=12,
                        color=colors["MUTED"],
                    ),

                    ft.Text(
                        status_text,
                        size=11,
                        color=status_color,
                        weight=ft.FontWeight.BOLD,
                    ),

                    (
                        ft.Row(
                            controls=actions,
                            alignment=ft.MainAxisAlignment.END,
                        )
                        if actions
                        else ft.Container()
                    ),
                ],
                spacing=8,
            ),
        )

    # ==================================================
    # OPEN NOTIFICATIONS
    # ==================================================

    def open_notifications(e=None):

        colors = theme.get_colors()
        user_id = get_current_user_id()

        if user_id is None:
            return

        try:
            mark_connection_requests_read(user_id)
            mark_response_notifications_read()

        except sqlite3.Error as error:
            print("Unable to mark notifications as read:", error)

        if app_started:
            refresh_page()

        notifications = get_all_notifications()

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

    # ==================================================
    # NOTIFICATION BUTTON
    # ==================================================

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

    # ==================================================
    # RESPONSIVE CONTENT PADDING
    # ==================================================

    def get_content_padding():

        width = page.width or 800

        if width < 500:
            return 10
        elif width < MOBILE_BREAKPOINT:
            return 15

        return 22

    # ==================================================
    # MAIN UI CONTAINERS
    # ==================================================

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

    # ==================================================
    # THEME MANAGEMENT
    # ==================================================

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

    # ==================================================
    # LOGOUT
    # ==================================================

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
                    ft.TextButton("No", on_click=close_dialog),
                    ft.TextButton("Yes", on_click=confirm_logout),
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

    # ==================================================
    # BRAND
    # ==================================================

    def make_brand(name_size, logo_size):

        colors = theme.get_colors()

        return ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Image(
                            src="logo.png",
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

    # ==================================================
    # MOBILE HEADER
    # ==================================================

    def update_mobile_header():

        colors = theme.get_colors()

        mobile_header.bgcolor = colors["BG"]
        mobile_header.border = None

        mobile_header.content = ft.Row(
            controls=[
                make_brand(21, 34),
                ft.Container(expand=True),
                make_notification_button(),
                make_theme_button(),
                make_logout_button(),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    # ==================================================
    # PAGE CONTENT
    # ==================================================

    def build_page_content(name):

        colors = theme.get_colors()

        if name == "Admin Panel":

            page_content = admin.build(page)

        elif name == "Audit History":

            page_content = auditor.build(page)

        elif name == "Sports Events":

            page_content = sports_events.build(page)

        elif name == "Dashboard":

         page_content = dashboard.build(
            current_user=current_user,
            on_find_partners=lambda: navigate("Find Partners"),
            on_view_venues=lambda: navigate("Sports Venues"),
            on_recommend_venue=lambda: navigate("Recommendations"),
        )

        elif name == "Profile":

            page_content = profile.build(
                user_id=(current_user or {}).get("user_id"),
                acting_user_id=(current_user or {}).get("user_id"),
                email=(current_user or {}).get("email", ""),
                full_name=(current_user or {}).get("full_name", ""),
                on_logout=show_login,
                on_profile_saved=lambda: navigate("Dashboard"),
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

    # ==================================================
    # DESKTOP SIDEBAR
    # ==================================================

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
                    content=make_brand(23, 38),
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

                ft.Divider(color=colors["BORDER"]),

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

    # ==================================================
    # MOBILE NAVIGATION
    # ==================================================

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

    # ==================================================
    # NAVIGATION REFRESH
    # ==================================================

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
            session_data = page.data

            if (
                not isinstance(session_data, dict)
                or not session_data.get("session_token")
            ):
                show_login()

            return

        current_page = name
        refresh_page()

    # ==================================================
    # RESPONSIVE LAYOUT
    # ==================================================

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

    # ==================================================
    # LOGIN AND SIGNUP
    # ==================================================

    def show_login(e=None):

        nonlocal current_user
        nonlocal current_page
        nonlocal app_started

        current_user = None
        current_page = "Dashboard"
        app_started = False

        existing_data = page.data
        if isinstance(existing_data, dict):
            session_token = existing_data.get("session_token")
            if session_token:
                revoke_session_token(session_token)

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

    # ==================================================
    # LOGIN SUCCESS
    # ==================================================

    def handle_login_success(user):

        nonlocal current_user
        nonlocal current_page

        current_user = dict(user)

        user_id = current_user.get("user_id")

        session_token = create_user_session(user_id)

        page.data = {
            "user": current_user,
            "session_token": session_token,
        }

        if is_profile_complete(user_id):
            current_page = "Dashboard"
        else:
            current_page = "Profile"

        show_app()

    # ==================================================
    # OPEN MAIN APPLICATION
    # ==================================================

    def show_app():

        nonlocal app_started
        nonlocal is_mobile

        app_started = True

        page.padding = 0
        page.spacing = 0
        page.bgcolor = theme.get_colors()["BG"]

        page.theme_mode = (
            ft.ThemeMode.LIGHT
            if theme.current_theme == "light"
            else ft.ThemeMode.DARK
        )

        width = page.width or 800
        is_mobile = width < MOBILE_BREAKPOINT

        content_area.padding = get_content_padding()

        page.clean()
        page.add(root)

        sidebar.visible = not is_mobile
        mobile_header.visible = is_mobile
        mobile_nav.visible = is_mobile

        refresh_page()

    # ==================================================
    # APPLICATION STARTUP
    # ==================================================

    page.on_resize = update_layout

    show_login()


# ==================================================
# RUN APPLICATION
# ==================================================

init_db()

from data.seed_demo import initialize_demo_accounts

initialize_demo_accounts()

ft.run(
    main,
    assets_dir="assets",
)

