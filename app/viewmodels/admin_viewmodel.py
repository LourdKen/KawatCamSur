"""ViewModel for administrator operations."""

from app.repositories import admin_repository


class AdminViewModel:
    """Coordinate administrator dashboard operations."""

    def __init__(self, repository=None):
        self.repository = (
            repository if repository is not None
            else admin_repository
        )

    def get_users(self, admin_id):
        return self.repository.fetch_users(admin_id)

    def get_audit_records(
        self, admin_id, limit=None, account_id=None
    ):
        return self.repository.fetch_audit_records(
            admin_id, limit=limit, account_id=account_id
        )

    def get_password_reset_requests(self, admin_id):
        return self.repository.fetch_password_reset_requests(admin_id)

    def approve_password_reset(self, reset_id, admin_id):
        return self.repository.approve_reset(reset_id, admin_id)

    def reject_password_reset(self, reset_id, admin_id):
        return self.repository.reject_reset(reset_id, admin_id)

    def set_user_active(self, user_id, is_active, admin_id):
        return self.repository.update_user_status(
            user_id, is_active, admin_id
        )

    def set_user_role(self, user_id, new_role, admin_id):
        return self.repository.update_user_role(
            user_id, new_role, admin_id
        )

    def get_venues(self, status, admin_id):
        return self.repository.fetch_venues(status, admin_id)

    def delete_venue(self, venue_id, admin_id):
        return self.repository.remove_venue(venue_id, admin_id)
