"""ViewModel for sports venue operations."""

from app.repositories import venue_repository
from database import require_user_permission


class VenueViewModel:
    """Coordinate venue retrieval, validation, and submission."""

    def __init__(self, repository=None, permission_checker=None):
        self.repository = (
            repository if repository is not None else venue_repository
        )
        self.permission_checker = (
            permission_checker
            if permission_checker is not None
            else require_user_permission
        )

    def get_approved_venues(self, default_center=(13.58, 123.28)):
        """Retrieve and format approved venues for the map and venue list."""
        saved = []

        for row in self.repository.get_approved_venues():
            latitude = row["latitude"]
            longitude = row["longitude"]

            if latitude is None or longitude is None:
                latitude, longitude = default_center

            address_parts = [
                part
                for part in (row["address"], row["municipality"])
                if part
            ]

            saved.append({
                "name": row["name"],
                "location": ", ".join(address_parts) or "Camarines Sur",
                "sports": [
                    sport.strip()
                    for sport in (row["sports"] or "").split(",")
                    if sport.strip()
                ],
                "description": (
                    row["description"] or "No description provided."
                ),
                "latitude": latitude,
                "longitude": longitude,
            })

        return saved

    def submit_venue(
        self,
        user_id,
        name,
        municipality,
        address,
        description,
        latitude,
        longitude,
        selected_sports,
        other_sport=None,
    ):
        """Validate and submit a venue for administrator approval."""

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Please enter the venue name.")

        if not isinstance(municipality, str) or not municipality.strip():
            raise ValueError("Please select a municipality or city.")

        if not isinstance(address, str) or not address.strip():
            raise ValueError("Please enter the complete address.")

        if not isinstance(description, str) or not description.strip():
            raise ValueError("Please provide a venue description.")

        if latitude is None or longitude is None:
            raise ValueError(
                "Please select the exact venue location on the map."
            )

        if not selected_sports:
            raise ValueError("Please select at least one sport.")

        submitted_sports = set(selected_sports)

        if "Other" in submitted_sports:
            if not isinstance(other_sport, str) or not other_sport.strip():
                raise ValueError("Please specify the other sport.")

            submitted_sports.discard("Other")
            submitted_sports.add(other_sport.strip())

        # Check permission before creating or retrieving sport records.
        self.permission_checker(user_id, "submit_venue")

        sport_ids = [
            self.repository.create_sport(sport)
            for sport in submitted_sports
        ]

        return self.repository.submit_venue(
            name=name.strip(),
            added_by=user_id,
            sport_ids=sport_ids,
            address=address.strip(),
            municipality=municipality.strip(),
            description=description.strip(),
            latitude=latitude,
            longitude=longitude,
        )
