import flet as ft
from app import theme
from database import get_user, get_user_sports, save_user_profile


def build(
    user_id=None,
    acting_user_id=None,
    email="",
    full_name="",
    on_logout=None,
    on_profile_saved=None,
):
    colors = theme.get_colors()

    # =====================================
    # LOAD SAVED PROFILE
    # =====================================

    profile_data = {
        "name": full_name or "",
        "email": email or "",
        "location": "",
        "skill": "",
        "bio": "",
        "sports": [],
    }

    load_error = None
    saved_sports = []

    if user_id:
        try:
            user = get_user(user_id)

            if user:
                profile_data["name"] = user.get("full_name") or ""
                profile_data["email"] = user.get("email") or ""
                profile_data["location"] = user.get("municipality") or ""
                profile_data["bio"] = user.get("bio") or ""

            saved_sports = get_user_sports(user_id)

            profile_data["sports"] = [
                sport["name"] for sport in saved_sports
            ]

            if saved_sports:
                profile_data["skill"] = (
                    saved_sports[0]["skill_level"].capitalize()
                )

        except Exception as error:
            load_error = str(error)

    selected_sports = profile_data["sports"].copy()

    # =====================================
    # PROFILE FIELDS
    # =====================================

    name_field = ft.TextField(
        label="Full Name",
        value=profile_data["name"],
        border_radius=10,
        expand=True,
    )

    email_field = ft.TextField(
        label="Email Address",
        value=profile_data["email"],
        read_only=True,
        border_radius=10,
        expand=True,
    )

    location_field = ft.TextField(
        label="Location",
        hint_text="Enter your city, municipality, or barangay",
        value=profile_data["location"],
        border_radius=10,
        expand=True,
    )

    skill_field = ft.Dropdown(
        label="Skill Level",
        value=profile_data["skill"] or None,
        options=[
            ft.dropdown.Option("Beginner"),
            ft.dropdown.Option("Intermediate"),
            ft.dropdown.Option("Advanced"),
        ],
        border_radius=10,
        expand=True,
    )

    bio_field = ft.TextField(
        label="About Me",
        hint_text="Tell other users something about yourself...",
        value=profile_data["bio"],
        multiline=True,
        min_lines=3,
        max_lines=4,
        border_radius=10,
        expand=True,
    )

    # =====================================
    # SPORTS PREFERENCES
    # =====================================

    sports_options = [
        "Basketball",
        "Volleyball",
        "Badminton",
        "Football",
        "Swimming",
        "Tennis",
        "Running",
        "Cycling",
    ]

    # Include previously saved sports that are not
    # part of the original checkbox list.
    additional_sports = [
        sport for sport in selected_sports
        if sport.lower() not in [
            item.lower() for item in sports_options
        ]
    ]

    all_sports_options = sports_options + additional_sports

    other_sport_field = ft.TextField(
        label="Enter your preferred sport",
        hint_text="Type a sport not listed above",
        visible=False,
        border_radius=10,
        expand=True,
    )

    def update_sports(e):
        sport = e.control.label

        if e.control.value:
            if sport not in selected_sports:
                selected_sports.append(sport)
        else:
            if sport in selected_sports:
                selected_sports.remove(sport)

        e.page.update()

    sport_checkboxes = [
        ft.Checkbox(
            label=sport,
            value=sport in selected_sports,
            on_change=update_sports,
        )
        for sport in all_sports_options
    ]

    def toggle_other_sport(e):
        other_sport_field.visible = e.control.value

        if not e.control.value:
            other_sport_field.value = ""

        e.page.update()

    other_checkbox = ft.Checkbox(
        label="Other",
        value=False,
        on_change=toggle_other_sport,
    )

    sports_grid = ft.ResponsiveRow(
        controls=[
            ft.Container(
                content=checkbox,
                col={"xs": 6, "sm": 4, "md": 3},
            )
            for checkbox in sport_checkboxes
        ] + [
            ft.Container(
                content=other_checkbox,
                col={"xs": 6, "sm": 4, "md": 3},
            )
        ],
        spacing=5,
        run_spacing=5,
    )

    status_message = ft.Text(
        "",
        color=colors["GREEN"],
        size=13,
        text_align=ft.TextAlign.CENTER,
    )

    if load_error:
        status_message.value = (
            "Unable to load your saved profile. "
            "Please try reopening this page."
        )
        status_message.color = ft.Colors.RED

    profile_name = ft.Text(
        profile_data["name"] or "Your Name",
        size=23,
        weight=ft.FontWeight.BOLD,
        color=colors["WHITE"],
    )

    profile_email = ft.Text(
        profile_data["email"],
        size=13,
        color=colors["MUTED"],
    )

    # =====================================
    # LOGOUT CONFIRMATION
    # =====================================

    def close_logout_dialog(e):
        e.page.pop_dialog()

    def confirm_logout(e):
        e.page.pop_dialog()

        if on_logout:
            on_logout()

    logout_dialog = ft.AlertDialog(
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
                on_click=close_logout_dialog,
            ),
            ft.TextButton(
                "Yes",
                on_click=confirm_logout,
            ),
        ],
        actions_alignment=ft.MainAxisAlignment.CENTER,
        bgcolor=colors["CARD"],
    )

    def open_logout_dialog(e):
        e.page.show_dialog(logout_dialog)

    # =====================================
    # SAVE PROFILE FORM
    # =====================================

    def save_profile(e):
        if not user_id:
            status_message.value = (
                "Unable to save profile: User ID is missing."
            )
            status_message.color = ft.Colors.RED
            e.page.update()
            return

        new_name = (name_field.value or "").strip()
        new_location = (location_field.value or "").strip()
        new_skill = skill_field.value
        new_bio = (bio_field.value or "").strip()

        if not new_name:
            status_message.value = "Please enter your full name."
            status_message.color = ft.Colors.RED
            e.page.update()
            return

        if not new_location:
            status_message.value = "Please enter your location."
            status_message.color = ft.Colors.RED
            e.page.update()
            return

        if not new_skill:
            status_message.value = "Please select your skill level."
            status_message.color = ft.Colors.RED
            e.page.update()
            return

        final_sports = selected_sports.copy()

        if other_checkbox.value:
            custom_sport = (other_sport_field.value or "").strip()

            if not custom_sport:
                status_message.value = (
                    "Please enter your preferred sport."
                )
                status_message.color = ft.Colors.RED
                e.page.update()
                return

            if custom_sport.lower() not in [
                sport.lower() for sport in final_sports
            ]:
                final_sports.append(custom_sport)

        if not final_sports:
            status_message.value = (
                "Please select at least one sport."
            )
            status_message.color = ft.Colors.RED
            e.page.update()
            return

        try:
            save_user_profile(
                user_id=user_id,
                acting_user_id=acting_user_id,
                full_name=new_name,
                municipality=new_location,
                bio=new_bio,
                sports=final_sports,
                skill_level=new_skill,
            )

            # Update local profile information after successful saving.
            profile_data["name"] = new_name
            profile_data["location"] = new_location
            profile_data["skill"] = new_skill
            profile_data["bio"] = new_bio
            profile_data["sports"] = final_sports

            profile_name.value = new_name
            profile_email.value = profile_data["email"]

            status_message.value = (
                "Profile successfully saved!"
            )
            status_message.color = colors["GREEN"]

            e.page.update()

            if on_profile_saved:
                on_profile_saved()

        except Exception as error:
            print("Profile saving error:", error)

            status_message.value = (
                "Unable to save profile. Please try again."
            )
            status_message.color = ft.Colors.RED
            e.page.update()

    # =====================================
    # PROFILE CARD
    # =====================================

    profile_card = ft.Container(
        width=float("inf"),
        padding=ft.Padding(
            left=16,
            right=16,
            top=20,
            bottom=20,
        ),
        border_radius=18,
        bgcolor=colors["CARD"],
        border=ft.Border.all(1, colors["BORDER"]),
        content=ft.Column(
            controls=[
                # PROFILE HEADER
                ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.ACCOUNT_CIRCLE,
                            size=45,
                            color=colors["GREEN"],
                        ),
                        ft.Column(
                            controls=[
                                profile_name,
                                profile_email,
                            ],
                            spacing=3,
                            expand=True,
                        ),
                    ],
                    spacing=12,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),

                ft.Divider(color=colors["BORDER"]),

                # PERSONAL INFORMATION
                ft.Text(
                    "Personal Information",
                    size=18,
                    weight=ft.FontWeight.BOLD,
                    color=colors["WHITE"],
                ),

                name_field,
                email_field,
                location_field,
                skill_field,
                bio_field,

                ft.Divider(color=colors["BORDER"]),

                # SPORTS PREFERENCES
                ft.Text(
                    "Sports Preferences",
                    size=18,
                    weight=ft.FontWeight.BOLD,
                    color=colors["WHITE"],
                ),

                ft.Text(
                    "Select the sports you are interested in.",
                    size=13,
                    color=colors["MUTED"],
                ),

                sports_grid,
                other_sport_field,

                status_message,

                # SAVE BUTTON
                ft.Container(
                    content=ft.Button(
                        "Save Profile",
                        icon=ft.Icons.SAVE,
                        on_click=save_profile,
                        bgcolor=colors["GREEN"],
                        color="#0B1120",
                        width=200,
                    ),
                    alignment=ft.Alignment.CENTER,
                ),

                ft.Divider(color=colors["BORDER"]),

                # LOGOUT BUTTON
                ft.Container(
                    content=ft.Button(
                        "Log Out",
                        icon=ft.Icons.LOGOUT,
                        on_click=open_logout_dialog,
                        bgcolor=colors["CARD"],
                        color=ft.Colors.RED,
                        width=200,
                    ),
                    alignment=ft.Alignment.CENTER,
                ),
            ],
            spacing=14,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
    )

    # =====================================
    # RESPONSIVE PAGE
    # =====================================

    return ft.Container(
        expand=True,
        width=float("inf"),
        bgcolor=colors["BG"],
        padding=ft.Padding(
            left=10,
            right=10,
            top=12,
            bottom=12,
        ),
        content=ft.Column(
            controls=[
                # PAGE TITLE
                ft.Text(
                    "My Profile",
                    size=28,
                    weight=ft.FontWeight.BOLD,
                    color=colors["WHITE"],
                ),

                ft.Text(
                    "Complete your profile to introduce yourself "
                    "to the sports community.",
                    size=13,
                    color=colors["MUTED"],
                ),

                # VERTICALLY SCROLLABLE PROFILE
                ft.Container(
                    expand=True,
                    width=float("inf"),
                    content=ft.Column(
                        controls=[
                            profile_card,
                        ],
                        scroll=ft.ScrollMode.AUTO,
                        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                    ),
                ),
            ],
            expand=True,
            spacing=10,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
    )