"""ViewModel for dashboard data."""

from app.repositories import dashboard_repository


class DashboardViewModel:
    """Provide dashboard data to the dashboard page."""

    def __init__(self, repository=None):
        self.repository = (
            repository if repository is not None
            else dashboard_repository
        )

    def get_dashboard_data(self):
        """Return dashboard statistics and content."""
        return self.repository.fetch_dashboard_data()
