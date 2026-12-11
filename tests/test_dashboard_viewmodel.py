"""Tests for the dashboard ViewModel."""

from app.viewmodels.dashboard_viewmodel import DashboardViewModel


class FakeDashboardRepository:
    def fetch_dashboard_data(self):
        return {
            "stats": {"users": 10},
            "posts": [{"id": 1}],
            "venues": [{"id": 2}],
            "sports_events": [{"id": 3}],
        }

def test_get_dashboard_data_returns_repository_data():
    viewmodel = DashboardViewModel(
        repository=FakeDashboardRepository()
    )

    result = viewmodel.get_dashboard_data()

    assert result["stats"]["users"] == 10
    assert result["posts"] == [{"id": 1}]
    assert result["venues"] == [{"id": 2}]
    assert result["sports_events"] == [{"id": 3}]
