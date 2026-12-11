import pytest

from app.viewmodels.partner_finder_viewmodel import PartnerFinderViewModel


class FakePartnerRepository:
    def __init__(self):
        self.profiles = [{"user_id": 2, "name": "Test Player"}]
        self.requests = []
        self.sent = []
        self.responded = []

    def fetch_partner_profiles(self, current_user_id=None):
        return self.profiles

    def fetch_relationship_requests(self, current_user_id, player_id):
        return self.requests

    def send_connection_request(self, sender_id, receiver_id):
        self.sent.append((sender_id, receiver_id))
        return True

    def respond_to_request(self, receiver_id, request_id, decision):
        self.responded.append((receiver_id, request_id, decision))
        return True


@pytest.fixture
def setup_viewmodel():
    repository = FakePartnerRepository()
    viewmodel = PartnerFinderViewModel(repository)
    return viewmodel, repository


def test_get_partner_profiles(setup_viewmodel):
    viewmodel, repository = setup_viewmodel

    assert viewmodel.get_partner_profiles(1) == repository.profiles


def test_relationship_without_user(setup_viewmodel):
    viewmodel, _ = setup_viewmodel

    assert viewmodel.get_relationship(None, 2) == ("none", None)


def test_relationship_with_self(setup_viewmodel):
    viewmodel, _ = setup_viewmodel

    assert viewmodel.get_relationship(1, 1) == ("self", None)


def test_relationship_connected(setup_viewmodel):
    viewmodel, repository = setup_viewmodel
    repository.requests = [
        {
            "request_id": 10,
            "sender_id": 1,
            "receiver_id": 2,
            "status": "accepted",
        }
    ]

    assert viewmodel.get_relationship(1, 2) == ("connected", 10)


def test_relationship_incoming(setup_viewmodel):
    viewmodel, repository = setup_viewmodel
    repository.requests = [
        {
            "request_id": 11,
            "sender_id": 2,
            "receiver_id": 1,
            "status": "pending",
        }
    ]

    assert viewmodel.get_relationship(1, 2) == ("incoming", 11)


def test_relationship_sent(setup_viewmodel):
    viewmodel, repository = setup_viewmodel
    repository.requests = [
        {
            "request_id": 12,
            "sender_id": 1,
            "receiver_id": 2,
            "status": "pending",
        }
    ]

    assert viewmodel.get_relationship(1, 2) == ("sent", 12)


def test_relationship_none(setup_viewmodel):
    viewmodel, _ = setup_viewmodel

    assert viewmodel.get_relationship(1, 2) == ("none", None)


def test_send_connection_request(setup_viewmodel):
    viewmodel, repository = setup_viewmodel

    assert viewmodel.send_connection_request(1, 2) is True
    assert repository.sent == [(1, 2)]


def test_respond_to_request(setup_viewmodel):
    viewmodel, repository = setup_viewmodel

    assert viewmodel.respond_to_request(1, 15, "accepted") is True
    assert repository.responded == [(1, 15, "accepted")]
