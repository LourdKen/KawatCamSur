"""ViewModel for authentication and account registration."""

from app.repositories import user_repository


class AuthViewModel:
    """Coordinate login, registration, and password recovery."""

    def __init__(self, repository=None):
        self.repository = (
            repository if repository is not None
            else user_repository
        )

    def login(self, email, password):
        """Authenticate a user."""
        return self.repository.authenticate(email, password)

    def register(
        self, username, email, password, full_name
    ):
        """Register a new user account."""
        return self.repository.create_user(
            username, email, password, full_name
        )

    def request_password_reset(self, email):
        """Submit a password recovery request."""
        return self.repository.request_password_reset(email)

    def complete_password_reset(self, token, password):
        """Complete an approved password reset."""
        return self.repository.complete_password_reset(
            token, password
        )
