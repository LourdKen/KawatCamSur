"""Tests for the administrator ViewModel."""

from app.viewmodels.admin_viewmodel import AdminViewModel


class FakeAdminRepository:
    def fetch_users(self, admin_id):
        return [{"user_id": 1, "admin_id": admin_id}]

    def fetch_audit_records(self, admin_id, limit=None, account_id=None):
        return [{"admin_id": admin_id, "limit": limit, "account_id": account_id}]

    def fetch_password_reset_requests(self, admin_id):
        return [{"admin_id": admin_id}]

    def approve_reset(self, reset_id, admin_id):
        return f"code-{reset_id}-{admin_id}"

    def reject_reset(self, reset_id, admin_id):
        return (reset_id, admin_id)

    def update_user_status(self, user_id, is_active, admin_id):
        return (user_id, is_active, admin_id)

    def update_user_role(self, user_id, new_role, admin_id):
        return (user_id, new_role, admin_id)

    def fetch_venues(self, status, admin_id):
        return [{"status": status, "admin_id": admin_id}]

    def remove_venue(self, venue_id, admin_id):
        return (venue_id, admin_id)


def test_admin_viewmodel_forwards_dashboard_queries():
    vm = AdminViewModel(FakeAdminRepository())

    assert vm.get_users(7) == [{"user_id": 1, "admin_id": 7}]
    assert vm.get_audit_records(7, limit=None, account_id=3) == [
        {"admin_id": 7, "limit": None, "account_id": 3}
    ]
    assert vm.get_password_reset_requests(7) == [{"admin_id": 7}]


def test_admin_viewmodel_forwards_account_actions():
    vm = AdminViewModel(FakeAdminRepository())

    assert vm.set_user_active(4, False, 7) == (4, False, 7)
    assert vm.set_user_role(4, "auditor", 7) == (4, "auditor", 7)


def test_admin_viewmodel_forwards_password_reset_actions():
    vm = AdminViewModel(FakeAdminRepository())

    assert vm.approve_password_reset(12, 7) == "code-12-7"
    assert vm.reject_password_reset(12, 7) == (12, 7)


def test_admin_viewmodel_forwards_venue_actions():
    vm = AdminViewModel(FakeAdminRepository())

    assert vm.get_venues("pending", 7) == [
        {"status": "pending", "admin_id": 7}
    ]
    assert vm.delete_venue(9, 7) == (9, 7)
