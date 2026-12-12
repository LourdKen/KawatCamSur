import asyncio
import email
import sqlite3

import flet as ft

from app.viewmodels.auth_viewmodel import AuthViewModel
from database import LoginLockedError

# =====================================
# KAWATCAMSUR COLORS
# =====================================

BG = "#0B1120"
CARD = "#99182235"
INPUT_BG = "#55111C2F"
TEAL = "#14B8A6"
WHITE = "#F8FAFC"
MUTED = "#94A3B8"
BORDER = "#55FFFFFF"
ERROR = "#F87171"


# =====================================
# LOGIN PAGE
# =====================================

def build(on_signup=None, on_success=None):
    """Login screen.

    on_signup  - called when "Sign Up" is clicked (your teammate's navigation).
    on_success - called with the user dict after a valid login, e.g. to open
                 the dashboard. If not given, a welcome message is shown.
    """

    auth_viewmodel = AuthViewModel()

    # =================================
    # INPUT FIELDS
    # =================================

    email_field = ft.TextField(
        hint_text="name@example.com",
        prefix_icon=ft.Icons.EMAIL_OUTLINED,
        keyboard_type=ft.KeyboardType.EMAIL,
        bgcolor=INPUT_BG,
        color=WHITE,
        border_color=BORDER,
        focused_border_color=TEAL,
        border_radius=9,
    )

    password_field = ft.TextField(
        hint_text="Enter your password",
        prefix_icon=ft.Icons.LOCK_OUTLINE,
        password=True,
        can_reveal_password=True,
        bgcolor=INPUT_BG,
        color=WHITE,
        border_color=BORDER,
        focused_border_color=TEAL,
        border_radius=9,
    )

    error_text = ft.Text(
        "",
        color=ERROR,
        size=12,
        visible=False,
        text_align=ft.TextAlign.CENTER,
    )

    # =================================
    # ACTIONS
    # =================================

    def show_error(message):
        error_text.value = message
        error_text.visible = True
        error_text.update()


    countdown_active = False

    async def run_lockout_countdown(seconds):
        nonlocal countdown_active
        countdown_active = True

        try:
            for remaining in range(max(1, int(seconds)), 0, -1):
                minutes, secs = divmod(remaining, 60)
                error_text.value = (
                    f"Too many failed attempts. Try again in "
                    f"{minutes}m {secs:02d}s."
                )
                error_text.visible = True
                error_text.update()

                await asyncio.sleep(1)

            error_text.value = "Cooldown finished. You can try again."
            error_text.update()

        finally:
            countdown_active = False

    def show_forgot_password(e):
        page = e.control.page

        reset_email = ft.TextField(
            label="Registered Email Address",
            hint_text="name@example.com",
            prefix_icon=ft.Icons.EMAIL_OUTLINED,
            keyboard_type=ft.KeyboardType.EMAIL,
            autofocus=True,
        )

        def submit_request(ev):
            email = (reset_email.value or "").strip()

            if not email:
                reset_email.error_text = "Please enter your email."
                reset_email.update()
                return

            auth_viewmodel.request_password_reset(email)

            page.pop_dialog()
            page.show_dialog(
                ft.SnackBar(
                    content=ft.Text(
                        "If an account matches that email, "
                        "a password recovery request has been submitted."
                    )
                )
            )

        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Forgot Password?"),
                content=ft.Column(
                    tight=True,
                    controls=[
                        ft.Text(
                            "Enter your registered email address. "
                            "An administrator will review your request."
                        ),
                        reset_email,
                    ],
                ),
                actions=[
                    ft.TextButton(
                        "Cancel",
                        on_click=lambda ev: page.pop_dialog(),
                    ),
                    ft.Button(
                        "Submit Request",
                        on_click=submit_request,
                    ),
                ],
            )
        )
    def show_recovery_code(e):
        page = e.control.page

        code_field = ft.TextField(
            label="Recovery Code",
            hint_text="Enter the code provided by the admin",
            prefix_icon=ft.Icons.KEY_OUTLINED,
            autofocus=True,
        )

        new_password = ft.TextField(
            label="New Password",
            password=True,
            can_reveal_password=True,
            prefix_icon=ft.Icons.LOCK_OUTLINE,
        )

        confirm_password = ft.TextField(
            label="Confirm New Password",
            password=True,
            can_reveal_password=True,
            prefix_icon=ft.Icons.LOCK_OUTLINE,
        )

        def submit_reset(ev):
            token = (code_field.value or "").strip()
            password = new_password.value or ""
            confirmation = confirm_password.value or ""

            if not token:
                code_field.error_text = "Enter your recovery code."
                code_field.update()
                return

            if len(password) < 8:
                new_password.error_text = "Password must be at least 8 characters."
                new_password.update()
                return

            if password != confirmation:
                confirm_password.error_text = "Passwords do not match."
                confirm_password.update()
                return

            try:
                success = auth_viewmodel.complete_password_reset(token, password)
            except ValueError as ex:
                new_password.error_text = str(ex)
                new_password.update()
                return
            except sqlite3.Error:
                page.show_dialog(
                    ft.SnackBar(
                        content=ft.Text(
                            "Unable to reset your password. Please try again."
                        )
                    )
                )
                return

            if not success:
                code_field.error_text = "Invalid or expired recovery code."
                code_field.update()
                return

            page.pop_dialog()

            password_field.value = ""
            email_field.value = ""
            show_error("")

            page.show_dialog(
                ft.SnackBar(
                    content=ft.Text(
                        "Password reset successful! You can now log in."
                    )
                )
            )

        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Reset Your Password"),
                content=ft.Column(
                    tight=True,
                    controls=[
                        ft.Text(
                            "Enter the one-time recovery code provided "
                            "by your administrator, then choose a new password."
                        ),
                        code_field,
                        new_password,
                        confirm_password,
                    ],
                ),
                actions=[
                    ft.TextButton(
                        "Cancel",
                        on_click=lambda ev: page.pop_dialog(),
                    ),
                    ft.Button(
                        "Reset Password",
                        on_click=submit_reset,
                    ),
                ],
            )
        )
    def do_login(e):
        page = e.control.page

        email = (email_field.value or "").strip()
        password = password_field.value or ""

        print("LOGIN DEBUG")
        print("Email received:", repr(email))
        print("Password length:", len(password))
        print("Database path:", __import__("database").DB_PATH)

        if not email or not password:
            show_error("Enter your email and password.")
            return

        # Authenticate and handle temporary account lockout.
        try:
            user = auth_viewmodel.login(email, password)
        except LoginLockedError as error:
            if not countdown_active:
                page.run_task(
                    run_lockout_countdown,
                    error.remaining_seconds,
                )
            return

        if user is None:
            show_error("Invalid email or password.")
            return

        error_text.visible = False
        error_text.update()

        # keep the logged-in user so other pages can use it
        page.data = {"user": user}

        if on_success:
            on_success(user)
        else:
            page.show_dialog(
                ft.SnackBar(
                    content=ft.Text(f"Welcome, {user['full_name']}!")
                )
            )

    password_field.on_submit = do_login

    # =================================
    # GLASS LOGIN CARD
    # =================================

    login_card = ft.Container(
        width=430,
        padding=30,
        bgcolor=CARD,
        border=ft.Border.all(1, BORDER),
        border_radius=22,
        content=ft.Column(
            spacing=18,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[

                # BRAND
                ft.Column(
                    spacing=8,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Row(
                            alignment=ft.MainAxisAlignment.CENTER,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=10,
                            controls=[
                                ft.Image(
                                    src="logo.png",
                                    width=46,
                                    height=46,
                                    fit=ft.BoxFit.CONTAIN,
                                ),
                                ft.Text(
                                    "KawatCamSur",
                                    size=27,
                                    weight=ft.FontWeight.BOLD,
                                    color=TEAL,
                                ),
                            ],
                        ),
                        ft.Text(
                            "FIND YOUR GAME. FIND YOUR PEOPLE.",
                            size=10,
                            color=MUTED,
                            text_align=ft.TextAlign.CENTER,
                        ),
                    ],
                ),

                ft.Divider(color="#44FFFFFF"),

                # WELCOME
                ft.Column(
                    spacing=7,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Text(
                            "Welcome",
                            size=30,
                            weight=ft.FontWeight.BOLD,
                            color=WHITE,
                        ),
                        ft.Text(
                            "Enter your credentials to access your account.",
                            size=12,
                            color=MUTED,
                            text_align=ft.TextAlign.CENTER,
                        ),
                    ],
                ),

                # EMAIL
                ft.Column(
                    spacing=7,
                    controls=[
                        ft.Text(
                            "Email Address",
                            color=WHITE,
                            size=13,
                        ),
                        email_field,
                    ],
                ),

                # PASSWORD
                ft.Column(
                    spacing=7,
                    controls=[
                        ft.Text(
                            "Password",
                            color=WHITE,
                            size=13,
                        ),
                        password_field,
                    ],
                ),

                # ERROR MESSAGE (hidden until a login fails)
                error_text,

                # SIGN IN BUTTON
                ft.Button(
                    "Login",
                    height=48,
                    width=float("inf"),
                    bgcolor=TEAL,
                    color=WHITE,
                    on_click=do_login,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(
                            radius=10,
                        ),
                    ),
                ),

                # FORGOT PASSWORD - BELOW LOGIN BUTTON
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        ft.TextButton(
                            "Forgot password?",
                            style=ft.ButtonStyle(
                                color=TEAL,
                            ),
                            on_click=show_forgot_password,
                        ),
                        ft.TextButton(
                            "I have a recovery code",
                            style=ft.ButtonStyle(color=TEAL),
                            on_click=show_recovery_code,
                        ),
                    ],
                ),

                # SIGNUP NAVIGATION
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=4,
                    controls=[
                        ft.Text(
                            "Don't have an account?",
                            color=MUTED,
                            size=12,
                        ),
                        ft.TextButton(
                            "Sign Up",
                            style=ft.ButtonStyle(
                                color=TEAL,
                            ),
                            on_click=on_signup,
                        ),
                    ],
                ),
            ],
        ),
    )

    # =================================
    # FULL SCREEN SPORTS BACKGROUND
    # =================================

    return ft.Container(
        expand=True,
        bgcolor=BG,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        content=ft.Stack(
            expand=True,
            controls=[

                # BACKGROUND IMAGE
                ft.Image(
                    src="wakeboarding-camsur-philippines2_LEAD1.png",
                    fit=ft.BoxFit.COVER,
                    width=float("inf"),
                    height=float("inf"),
                ),

                # DARK OVERLAY
                ft.Container(
                    expand=True,
                    bgcolor="#66071120",
                    padding=20,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Column(
                        scroll=ft.ScrollMode.AUTO,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        alignment=ft.MainAxisAlignment.CENTER,
                        controls=[
                            login_card,
                        ],
                    ),
                ),
            ],
        ),
    )




