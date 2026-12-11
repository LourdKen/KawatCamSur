import pytest

from app.viewmodels.venue_viewmodel import VenueViewModel


class FakeVenueRepository:
    def __init__(self):
        self.created_sports = []
        self.submitted_venue = None

    def create_sport(self, name):
        self.created_sports.append(name)
        return len(self.created_sports)

    def submit_venue(self, **kwargs):
        self.submitted_venue = kwargs
        return 123


def allow_permission(user_id, permission):
    assert user_id == 10
    assert permission == "submit_venue"


def test_submit_venue_successfully():
    repository = FakeVenueRepository()
    viewmodel = VenueViewModel(repository, allow_permission)

    result = viewmodel.submit_venue(
        user_id=10,
        name=" Test Venue ",
        municipality=" Naga City ",
        address=" Test Street ",
        description=" Test Description ",
        latitude=13.6218,
        longitude=123.1948,
        selected_sports={"Basketball"},
    )

    assert result == 123
    assert repository.submitted_venue["name"] == "Test Venue"
    assert repository.submitted_venue["municipality"] == "Naga City"
    assert repository.submitted_venue["sport_ids"] == [1]


@pytest.mark.parametrize(
    "overrides",
    [
        {"name": " "},
        {"municipality": ""},
        {"address": " "},
        {"description": ""},
        {"latitude": None},
        {"longitude": None},
        {"selected_sports": set()},
    ],
)
def test_invalid_venue_data_is_rejected(overrides):
    repository = FakeVenueRepository()
    viewmodel = VenueViewModel(repository, allow_permission)

    data = {
        "user_id": 10,
        "name": "Test Venue",
        "municipality": "Naga City",
        "address": "Test Street",
        "description": "Test Description",
        "latitude": 13.6218,
        "longitude": 123.1948,
        "selected_sports": {"Basketball"},
    }
    data.update(overrides)

    with pytest.raises(ValueError):
        viewmodel.submit_venue(**data)

    assert repository.created_sports == []


def test_other_sport_is_replaced_with_custom_name():
    repository = FakeVenueRepository()
    viewmodel = VenueViewModel(repository, allow_permission)

    viewmodel.submit_venue(
        user_id=10,
        name="Test Venue",
        municipality="Naga City",
        address="Test Street",
        description="Test Description",
        latitude=13.6218,
        longitude=123.1948,
        selected_sports={"Other"},
        other_sport="Volleyball",
    )

    assert repository.created_sports == ["Volleyball"]


def test_missing_other_sport_is_rejected():
    repository = FakeVenueRepository()
    viewmodel = VenueViewModel(repository, allow_permission)

    with pytest.raises(ValueError):
        viewmodel.submit_venue(
            user_id=10,
            name="Test Venue",
            municipality="Naga City",
            address="Test Street",
            description="Test Description",
            latitude=13.6218,
            longitude=123.1948,
            selected_sports={"Other"},
        )

    assert repository.created_sports == []


def test_permission_is_checked_before_creating_sport():
    repository = FakeVenueRepository()

    def deny_permission(user_id, permission):
        raise PermissionError("Access denied.")

    viewmodel = VenueViewModel(repository, deny_permission)

    with pytest.raises(PermissionError):
        viewmodel.submit_venue(
            user_id=10,
            name="Test Venue",
            municipality="Naga City",
            address="Test Street",
            description="Test Description",
            latitude=13.6218,
            longitude=123.1948,
            selected_sports={"Basketball"},
        )

    assert repository.created_sports == []


class FakeVenueReadRepository:
    def __init__(self, venues):
        self.venues = venues

    def get_approved_venues(self):
        return self.venues


def test_get_approved_venues_formats_database_records():
    repository = FakeVenueReadRepository([
        {
            "name": "Test Sports Center",
            "address": "Test Street",
            "municipality": "Naga City",
            "sports": "Basketball, Volleyball",
            "description": "Indoor sports facility.",
            "latitude": 13.62,
            "longitude": 123.19,
        }
    ])
    viewmodel = VenueViewModel(repository)

    result = viewmodel.get_approved_venues()

    assert len(result) == 1
    assert result[0]["name"] == "Test Sports Center"
    assert result[0]["location"] == "Test Street, Naga City"
    assert result[0]["sports"] == ["Basketball", "Volleyball"]
    assert result[0]["latitude"] == 13.62
    assert result[0]["longitude"] == 123.19


def test_get_approved_venues_uses_default_map_coordinates():
    repository = FakeVenueReadRepository([
        {
            "name": "Venue Without Coordinates",
            "address": "Main Road",
            "municipality": "Naga City",
            "sports": None,
            "description": None,
            "latitude": None,
            "longitude": None,
        }
    ])
    viewmodel = VenueViewModel(repository)

    result = viewmodel.get_approved_venues()

    assert result[0]["latitude"] == 13.58
    assert result[0]["longitude"] == 123.28
    assert result[0]["sports"] == []
    assert result[0]["description"] == "No description provided."
