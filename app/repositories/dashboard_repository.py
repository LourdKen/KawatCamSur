"""Database operations for dashboard data."""

from database import get_dashboard_data


def fetch_dashboard_data():
    """Retrieve all data required by the dashboard."""
    return get_dashboard_data()
