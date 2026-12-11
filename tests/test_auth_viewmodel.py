"""Tests for authentication ViewModel operations."""

from app.viewmodels.auth_viewmodel import AuthViewModel


class FakeAuthRepository:
    def __init__(self):
        self.calls = []

    def authenticate(self, email, password):
        self.calls.append(("login", email, password))
        return {"user_id": 1, "email": email}

    def create_user(self, username, email, password, full_name):
        self.calls.append(
            ("register", username, email, password, full_name)
        )
        return 10

    def request_password_reset(self, email):
        self.calls.append(("request_reset", email))
        return True

    def complete_password_reset(self, token, password):
        self.calls.append(("complete_reset", token, password))
        return True


def test_auth_viewmodel_login():
    repository = FakeAuthRepository()
    viewmodel = AuthViewModel(repository)

    result = viewmodel.login("user@example.com", "password123")

    assert result == {"user_id": 1, "email": "user@example.com"}
    assert repository.calls == [
        ("login", "user@example.com", "password123")
    ]


def test_auth_viewmodel_register():
    repository = FakeAuthRepository()
    viewmodel = AuthViewModel(repository)

    result = viewmodel.register(
        "testuser",
        "user@example.com",
        "password123",
        "Test User",
    )

    assert result == 10
    assert repository.calls == [
        (
            "register",
            "testuser",
            "user@example.com",
            "password123",
            "Test User",
        )
    ]


def test_auth_viewmodel_requests_password_reset():
    repository = FakeAuthRepository()
    viewmodel = AuthViewModel(repository)

    result = viewmodel.request_password_reset("user@example.com")

    assert result is True
    assert repository.calls == [
        ("request_reset", "user@example.com")
    ]


def test_auth_viewmodel_completes_password_reset():
    repository = FakeAuthRepository()
    viewmodel = AuthViewModel(repository)

    result = viewmodel.complete_password_reset(
        "recovery-token",
        "newpassword123",
    )

    assert result is True
    assert repository.calls == [
        ("complete_reset", "recovery-token", "newpassword123")
    ]
