
"""
Content-Based Filtering recommendation service.

Features:
- Sports preference matching: 70%
- Municipality matching: 20%
- Venue rating: 10%

Similarity method:
Weighted feature matching.

Only approved venues are considered.
"""

from database import get_user, get_user_sports, list_venues


def recommend_venues(user_id, limit=10):
    """
    Recommend venues based on the user's sports preferences,
    municipality, and venue ratings.

    Returns a ranked list of venue dictionaries containing:
    - match_score
    - match_reasons
    """

    if not isinstance(limit, int) or limit < 1:
        raise ValueError("Limit must be a positive integer.")

    user = get_user(user_id)

    if not user:
        return []

    # Retrieve user preferences.
    user_sports = get_user_sports(user_id)

    preferred_sports = {
        sport["name"].strip().casefold()
        for sport in user_sports
    }

    user_municipality = (
        user.get("municipality") or ""
    ).strip().casefold()

    # Retrieve approved venues only.
    venues = list_venues(status="approved")

    recommendations = []

    for venue in venues:
        score = 0
        total_weight = 0
        reasons = []

        # Feature 1: Sports preference matching (70%).
        venue_sports = {
            sport.strip().casefold()
            for sport in (venue.get("sports") or "").split(",")
            if sport.strip()
        }

        if preferred_sports:
            total_weight += 70

            matching_sports = preferred_sports.intersection(
                venue_sports
            )

            if matching_sports:
                sport_score = (
                    len(matching_sports) / len(preferred_sports)
                )

                score += sport_score * 70

                reasons.append(
                    "Matches your sports: "
                    + ", ".join(sorted(matching_sports))
                )

        # Feature 2: Municipality matching (20%).
        venue_municipality = (
            venue.get("municipality") or ""
        ).strip().casefold()

        if user_municipality:
            total_weight += 20

            if venue_municipality == user_municipality:
                score += 20
                reasons.append("Located in your municipality")

        # Feature 3: Venue rating (10%).
        total_weight += 10

        rating = venue.get("avg_rating")

        if rating is not None:
            rating_score = max(0, min(float(rating), 5)) / 5
            score += rating_score * 10

            if rating_score > 0:
                reasons.append("Has user ratings")

        # Normalize score based on available features.
        final_score = (
            (score / total_weight) * 100
            if total_weight
            else 0
        )

        venue["match_score"] = round(final_score, 2)
        venue["match_reasons"] = reasons

        recommendations.append(venue)

    # Highest matching score first.
    recommendations.sort(
        key=lambda item: (
            -item["match_score"],
            item["name"].casefold(),
        )
    )

    return recommendations[:limit]

