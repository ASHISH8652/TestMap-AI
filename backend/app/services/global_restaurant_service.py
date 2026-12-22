import logging

from .geocoding_service import geocoding_service
from .osm_restaurant_service import (
    osm_restaurant_service,
    RestaurantDiscoveryError
)


logger = logging.getLogger(__name__)


class GlobalRestaurantService:

    DEFAULT_RADIUS_KM = 5
    MAX_RADIUS_KM = 10
    MAX_RESULTS = 100

    async def discover_by_preferences(
        self,
        preferences: dict,
        latitude: float | None = None,
        longitude: float | None = None,
        limit: int = 5
    ) -> dict:

        location = preferences.get("city")

        # 1. Validate result limit

        if not 1 <= limit <= self.MAX_RESULTS:
            raise ValueError("Limit must be between 1 and 100.")

        # 2. Resolve location

        coordinates = None

        if latitude is not None and longitude is not None:

            coordinates = {
                "latitude": latitude,
                "longitude": longitude,
                "display_name": "User-provided coordinates",
                "source": "User"
            }

        elif location:

            coordinates = await geocoding_service.geocode_location(
                location
            )

        if not coordinates:

            return {
                "success": False,
                "status": "location_not_found",
                "message": "Unable to identify the requested location.",
                "location": location,
                "recommendations": []
            }

        # 3. Validate search radius

        radius = preferences.get("radius_km")

        if radius is None:
            radius = self.DEFAULT_RADIUS_KM

        radius = float(radius)

        if not 0 < radius <= self.MAX_RADIUS_KM:

            raise ValueError(
                "Global discovery radius must be between 0 and 10 km."
            )

        # 4. Discover restaurants

        try:

            restaurants = await (
                osm_restaurant_service.discover_restaurants(
                    latitude=coordinates["latitude"],
                    longitude=coordinates["longitude"],
                    radius_km=radius,
                    limit=self.MAX_RESULTS
                )
            )

        except RestaurantDiscoveryError as error:

            logger.warning(
                "Restaurant provider unavailable: %s",
                error
            )

            return {
                "success": False,
                "status": "provider_error",
                "message": str(error),
                "location": coordinates.get("display_name"),
                "source": "OpenStreetMap",
                "recommendations": []
            }

        # 5. Handle empty results

        if not restaurants:

            return {
                "success": True,
                "status": "no_results",
                "message": "No restaurants were found in this area.",
                "location": coordinates.get("display_name"),
                "source": "OpenStreetMap",
                "recommendations": []
            }

        # 6. Match cuisine preferences

        requested_cuisines = [
            cuisine.lower().strip()
            for cuisine in preferences.get("cuisines", [])
            if isinstance(cuisine, str) and cuisine.strip()
        ]

        for restaurant in restaurants:

            cuisine = (
                restaurant.get("cuisine_text") or ""
            ).lower()

            name = (
                restaurant.get("restaurant_name") or ""
            ).lower()

            score = 0.0

            for requested in requested_cuisines:

                if requested in cuisine:
                    score += 1.0

                elif requested in name:
                    score += 0.5

            restaurant["preference_match_score"] = round(
                score,
                3
            )

        # 7. Sort recommendations

        sort_by = preferences.get("sort_by", "relevance")

        if requested_cuisines:

            restaurants.sort(
                key=lambda item: item["preference_match_score"],
                reverse=True
            )

        elif sort_by == "rating":

            restaurants.sort(
                key=lambda item: (
                    item.get("rating_value") is not None,
                    item.get("rating_value") or 0
                ),
                reverse=True
            )

        # 8. Return response

        return {
            "success": True,
            "status": "success",
            "message": "Restaurants discovered successfully.",

            "location": coordinates.get("display_name"),

            "coordinates": {
                "latitude": coordinates["latitude"],
                "longitude": coordinates["longitude"]
            },

            "radius_km": radius,

            "source": "OpenStreetMap",

            "attribution": "\u00a9 OpenStreetMap contributors",

            "recommendations": restaurants[:limit]
        }


# Shared service instance

global_restaurant_service = GlobalRestaurantService()