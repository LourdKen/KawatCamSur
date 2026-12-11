import asyncio
import re
import time

import httpx

from database import get_geocoding_cache, save_geocoding_cache


NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"

HEADERS = {
    "User-Agent": "KawatCamSur/1.0",
    "Accept": "application/json",
}

REQUEST_TIMEOUT = 15.0
MIN_REQUEST_INTERVAL = 1.0

_request_lock = asyncio.Lock()
_last_request_time = 0.0


class GeocodingError(Exception):
    """Raised when the geocoding service cannot complete a request."""


async def geocode_address(query):
    global _last_request_time

    query = re.sub(r"\s+", " ", (query or "").strip())

    if not query:
        return None

    cache_key = query.casefold()

    # Check persistent cache first.
    cached_result = get_geocoding_cache(cache_key)

    if cached_result:
        return cached_result

    params = {
        "q": query,
        "format": "jsonv2",
        "limit": 1,
        "countrycodes": "ph",
    }

    async with _request_lock:

        # Check again in case another request cached this query.
        cached_result = get_geocoding_cache(cache_key)

        if cached_result:
            return cached_result

        elapsed = time.monotonic() - _last_request_time

        if elapsed < MIN_REQUEST_INTERVAL:
            await asyncio.sleep(
                MIN_REQUEST_INTERVAL - elapsed
            )

        _last_request_time = time.monotonic()

        try:
            async with httpx.AsyncClient(
                timeout=REQUEST_TIMEOUT,
                headers=HEADERS,
            ) as client:
                response = await client.get(
                    NOMINATIM_URL,
                    params=params,
                )

            if response.status_code == 429:
                raise GeocodingError(
                    "OpenStreetMap rate limit reached. "
                    "Please wait before searching again."
                )

            response.raise_for_status()

        except httpx.TimeoutException as error:
            raise GeocodingError(
                "The location search timed out. Please try again."
            ) from error

        except httpx.HTTPStatusError as error:
            raise GeocodingError(
                f"OpenStreetMap returned an HTTP error "
                f"({error.response.status_code}). "
                "Please try again later."
            ) from error

        except httpx.RequestError as error:
            raise GeocodingError(
                "Unable to connect to OpenStreetMap. "
                "Check your internet connection."
            ) from error

        try:
            results = response.json()

        except ValueError as error:
            raise GeocodingError(
                "OpenStreetMap returned an invalid response."
            ) from error

        if not isinstance(results, list):
            raise GeocodingError(
                "OpenStreetMap returned an unexpected response."
            )

        if not results:
            return None

        try:
            first_result = results[0]

            result = {
                "latitude": float(first_result["lat"]),
                "longitude": float(first_result["lon"]),
                "display_name": first_result.get(
                    "display_name",
                    query,
                ),
            }

            if not (
                -90 <= result["latitude"] <= 90
                and -180 <= result["longitude"] <= 180
            ):
                raise ValueError("Invalid coordinates.")

        except (KeyError, TypeError, ValueError, IndexError) as error:
            raise GeocodingError(
                "OpenStreetMap returned invalid location coordinates."
            ) from error

        # Cache only successful results.
        save_geocoding_cache(cache_key, result)

        return result
