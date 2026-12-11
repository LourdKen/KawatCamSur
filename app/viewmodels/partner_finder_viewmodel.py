"""ViewModel for partner discovery and connection requests."""

from app.repositories import partner_finder_repository


class PartnerFinderViewModel:
    """Coordinate partner profiles and connection relationships."""

    def __init__(self, repository=None):
        self.repository = (
            repository
            if repository is not None
            else partner_finder_repository
        )

    def get_partner_profiles(self, current_user_id=None):
        return self.repository.fetch_partner_profiles(current_user_id)

    def get_relationship(self, current_user_id, player_id):
        if current_user_id is None:
            return "none", None

        if player_id == current_user_id:
            return "self", None

        requests = self.repository.fetch_relationship_requests(
            current_user_id,
            player_id,
        )

        for request in requests:
            if request["status"] == "accepted":
                return "connected", request["request_id"]

        for request in requests:
            if (
                request["status"] == "pending"
                and request["receiver_id"] == current_user_id
            ):
                return "incoming", request["request_id"]

        for request in requests:
            if (
                request["status"] == "pending"
                and request["sender_id"] == current_user_id
            ):
                return "sent", request["request_id"]

        return "none", None

    def send_connection_request(self, sender_id, receiver_id):
        return self.repository.send_connection_request(
            sender_id,
            receiver_id,
        )

    def respond_to_request(self, receiver_id, request_id, decision):
        return self.repository.respond_to_request(
            receiver_id,
            request_id,
            decision,
        )
