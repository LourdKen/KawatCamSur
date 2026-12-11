"""ViewModel for read-only auditor operations."""

from app.repositories import auditor_repository


class AuditorViewModel:
    """Provide audit records and account data to auditors."""

    def __init__(self, repository=None):
        self.repository = (
            repository if repository is not None
            else auditor_repository
        )

    def get_audit_records(self, acting_user_id, limit=None):
        return self.repository.fetch_audit_records(
            acting_user_id, limit=limit
        )

    def get_users(self, acting_user_id):
        return self.repository.fetch_users(acting_user_id)
