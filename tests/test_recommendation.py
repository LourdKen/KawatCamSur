
"""Tests for the Content-Based Filtering recommendation service."""

import pytest

from app.services import recommendation


@pytest.fixture
def mock_user(monkeypatch):
    def fake_get_user(user_id):
        if user_id == 1:
            return {
                "user_id": 1,
                "municipality": "Naga",
            }
        return None

    def fake_get_user_sports(user_id):
        return [
            {"sport_id": 1, "name": "Basketball"},
            {"sport_id": 2, "name": "Volleyball"},
        ]

    venues = [
        {
            "venue_id": 1,
            "name": "Naga Sports Center",
            "municipality": "Naga",
            "sports": "Basketball, Volleyball",
            "avg_rating": 5.0,
        },
        {
            "venue_id": 2,
            "name": "Local Basketball Court",
            "municipality": "Naga",
            "sports": "Basketball",
            "avg_rating": 4.0,
        },
        {
            "venue_id": 3,
            "name": "Distant Football Field",
            "municipality": "Iriga",
            "sports": "Football",
            "avg_rating": 3.0,
        },
    ]

    monkeypatch.setattr(
        recommendation, "get_user", fake_get_user
    )
    monkeypatch.setattr(
        recommendation, "get_user_sports", fake_get_user_sports
    )
    monkeypatch.setattr(
        recommendation,
        "list_venues",
        lambda **kwargs: venues.copy(),
    )


def test_recommendations_are_ranked_by_score(mock_user):
    results = recommendation.recommend_venues(1)

    assert len(results) == 3
    assert results[0]["name"] == "Naga Sports Center"
    assert results[0]["match_score"] >= results[1]["match_score"]


def test_matching_sports_improve_score(mock_user):
    results = recommendation.recommend_venues(1)

    matching_venue = next(
        v for v in results
        if v["name"] == "Naga Sports Center"
    )

    non_matching_venue = next(
        v for v in results
        if v["name"] == "Distant Football Field"
    )

    assert matching_venue["match_score"] > non_matching_venue["match_score"]


def test_municipality_match_adds_reason(mock_user):
    results = recommendation.recommend_venues(1)

    local_venue = next(
        v for v in results
        if v["name"] == "Naga Sports Center"
    )

    assert "Located in your municipality" in local_venue["match_reasons"]


def test_rating_adds_recommendation_reason(mock_user):
    results = recommendation.recommend_venues(1)

    rated_venue = next(
        v for v in results
        if v["name"] == "Naga Sports Center"
    )

    assert "Has user ratings" in rated_venue["match_reasons"]


def test_nonexistent_user_returns_empty_list(mock_user):
    results = recommendation.recommend_venues(999)

    assert results == []


def test_limit_restricts_number_of_results(mock_user):
    results = recommendation.recommend_venues(1, limit=2)

    assert len(results) == 2


def test_invalid_limit_raises_error():
    with pytest.raises(ValueError):
        recommendation.recommend_venues(1, limit=0)
