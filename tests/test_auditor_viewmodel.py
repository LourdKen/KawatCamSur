"""Tests for the auditor ViewModel."""

from app.viewmodels.auditor_viewmodel import AuditorViewModel


class FakeAuditorRepository:
    def fetch_audit_records(self, acting_user_id, limit=None):
        return [{"acting_user_id": acting_user_id, "limit": limit}]

    def fetch_users(self, acting_user_id):
        return [{"acting_user_id": acting_user_id}]


def test_auditor_viewmodel_forwards_audit_query():
    vm = AuditorViewModel(FakeAuditorRepository())

    assert vm.get_audit_records(15, limit=None) == [
        {"acting_user_id": 15, "limit": None}
    ]


def test_auditor_viewmodel_forwards_user_query():
    vm = AuditorViewModel(FakeAuditorRepository())

    assert vm.get_users(15) == [{"acting_user_id": 15}]
