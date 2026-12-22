import asyncio
import logging
import time

import httpx


logger = logging.getLogger(__name__)


class RestaurantDiscoveryError(Exception):
    """Raised when all restaurant providers fail."""


class OSMRestaurantService:

    # Asia server is tested and working.
    # Global server is retained as a fallback.
    OVERPASS_URLS = [
        "https://ovp.dresel.systems/api-as/interpreter",
        "https://overpass-api.de/api/interpreter",
    ]

    USER_AGENT = "TasteMapAI/1.0"

    REQUEST_TIMEOUT = 90.0

    MAX_RADIUS_KM = 10

    MAX_RESULTS = 100

    CACHE_DURATION = 300

    def __init__(self):
        self.cache = {}
        self.last_request_time = 0.0
        self.request_lock = asyncio.Lock()

    async def discover_restaurants(
        self,
        latitude: float,
        longitude: float,
        radius_km: float = 5,
        limit: int = 20
    ) -> list:

        # 1. Validate input

        latitude = float(latitude)
        longitude = float(longitude)
        radius_km = float(radius_km)

        if not -90 <= latitude <= 90:
            raise ValueError("Invalid latitude.")

        if not -180 <= longitude <= 180:
            raise ValueError("Invalid longitude.")

        if not 0 < radius_km <= self.MAX_RADIUS_KM:
            raise ValueError("Radius must be between 0 and 10 km.")

        if not 1 <= limit <= self.MAX_RESULTS:
            raise ValueError("Limit must be between 1 and 100.")

        radius_meters = int(radius_km * 1000)

        # 2. Check cache

        cache_key = (
            round(latitude, 4),
            round(longitude, 4),
            radius_meters,
            limit
        )

        cached = self.cache.get(cache_key)

        if cached:
            results, timestamp = cached

            if time.time() - timestamp < self.CACHE_DURATION:
                logger.info("Returning cached restaurant results.")
                return results.copy()

        # 3. Build Overpass query

        query = f"""
        [out:json][timeout:60];

        (
          node["amenity"~"^(restaurant|cafe|fast_food|food_court)$"]
            (around:{radius_meters},{latitude},{longitude});

          way["amenity"~"^(restaurant|cafe|fast_food|food_court)$"]
            (around:{radius_meters},{latitude},{longitude});

          relation["amenity"~"^(restaurant|cafe|fast_food|food_court)$"]
            (around:{radius_meters},{latitude},{longitude});
        );

        out center tags;
        """

        headers = {
            "User-Agent": self.USER_AGENT
        }

        # 4. Try available Overpass servers

        data = None
        last_error = None
        valid_response_received = False

        for endpoint in self.OVERPASS_URLS:

            try:
                logger.info("Trying Overpass server: %s", endpoint)

                async with self.request_lock:

                    elapsed = (
                        time.monotonic() - self.last_request_time
                    )

                    if elapsed < 2.0:
                        await asyncio.sleep(2.0 - elapsed)

                    async with httpx.AsyncClient(
                        timeout=self.REQUEST_TIMEOUT,
                        headers=headers
                    ) as client:

                        response = await client.post(
                            endpoint,
                            data={"data": query}
                        )

                        self.last_request_time = time.monotonic()

                        response.raise_for_status()

                        result = response.json()

                if not isinstance(result, dict):
                    raise ValueError("Invalid Overpass response format.")

                if not isinstance(result.get("elements"), list):
                    raise ValueError("Missing restaurant elements.")

                valid_response_received = True

                data = result

                logger.info(
                    "Received %s elements from %s",
                    len(data["elements"]),
                    endpoint
                )

                # Use the first server returning actual results.
                if data["elements"]:
                    break

            except httpx.TimeoutException as error:

                last_error = error

                logger.warning(
                    "Overpass timeout: %s",
                    endpoint
                )

            except httpx.HTTPStatusError as error:

                last_error = error

                logger.warning(
                    "Overpass HTTP %s: %s",
                    error.response.status_code,
                    endpoint
                )

            except (httpx.HTTPError, ValueError) as error:

                last_error = error

                logger.warning(
                    "Overpass response error: %s",
                    endpoint
                )

        # 5. Handle provider failures

        if not valid_response_received:

            raise RestaurantDiscoveryError(
                "All restaurant discovery servers are currently "
                "unavailable. Please try again later."
            ) from last_error

        # 6. Normalize restaurant records

        restaurants = []

        for element in data.get("elements", []):

            tags = element.get("tags", {})

            center = element.get("center", {})

            lat = element.get("lat", center.get("lat"))
            lon = element.get("lon", center.get("lon"))

            if lat is None or lon is None:
                continue

            address = {
                "street": tags.get("addr:street"),
                "locality": (
                    tags.get("addr:suburb")
                    or tags.get("addr:neighbourhood")
                ),
                "city": tags.get("addr:city"),
                "state": tags.get("addr:state"),
                "postcode": tags.get("addr:postcode"),
                "country": tags.get("addr:country")
            }

            address = {
                key: value
                for key, value in address.items()
                if value
            }

            restaurant = {

                "restaurant_id": (
                    f"osm-{element['type']}-{element['id']}"
                ),

                "restaurant_name": (
                    tags.get("name")
                    or tags.get("brand")
                    or "Unnamed restaurant"
                ),

                "cuisine_text": tags.get(
                    "cuisine",
                    "Not specified"
                ),

                "latitude": float(lat),

                "longitude": float(lon),

                "address": address,

                "city_clean": address.get("city"),

                "rating_value": None,

                "price_range": None,

                "phone": (
                    tags.get("phone")
                    or tags.get("contact:phone")
                ),

                "website": (
                    tags.get("website")
                    or tags.get("contact:website")
                ),

                "opening_hours": tags.get("opening_hours"),

                "restaurant_type": tags.get("amenity"),

                "source": "OpenStreetMap",

                "source_url": (
                    f"https://www.openstreetmap.org/"
                    f"{element['type']}/{element['id']}"
                )
            }

            restaurants.append(restaurant)

        # 7. Remove duplicates

        unique_restaurants = {}

        for restaurant in restaurants:

            unique_restaurants[
                restaurant["restaurant_id"]
            ] = restaurant

        results = list(unique_restaurants.values())[:limit]

        # 8. Cache results

        self.cache[cache_key] = (
            results,
            time.time()
        )

        logger.info(
            "Restaurant discovery completed: %s results",
            len(results)
        )

        return results


# Shared service instance

osm_restaurant_service = OSMRestaurantService()