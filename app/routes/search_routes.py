import logging
import numpy as np

from fastapi import APIRouter, Query
from fastapi.encoders import jsonable_encoder

from ..services.location_service import find_nearby_restaurants
from ..services.recommendation_service import model_data
from ..services.global_restaurant_service import global_restaurant_service


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/search",
    tags=["Restaurant Search"]
)


def dataframe_to_json_records(results):

    results = results.replace(
        [np.inf, -np.inf],
        np.nan
    )

    results = results.astype(object).where(
        results.notna(),
        None
    )

    return jsonable_encoder(
        results.to_dict(orient="records")
    )


@router.get("/restaurants")
async def search_restaurants(
    q: str | None = None,
    city: str | None = None,
    cuisine: str | None = None,
    price_range: int | None = Query(default=None, ge=1, le=4),
    min_rating: float | None = Query(default=None, ge=0, le=5),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100)
):

    # 1. Search the existing restaurant dataset first.

    results = model_data.copy()

    if q:
        results = results[
            results["restaurant_name"].astype(str).str.contains(
                q,
                case=False,
                na=False,
                regex=False
            )
        ]

    if city:
        results = results[
            results["city_clean"].astype(str).str.contains(
                city,
                case=False,
                na=False,
                regex=False
            )
        ]

    if cuisine:
        results = results[
            results["cuisine_text"].astype(str).str.contains(
                cuisine,
                case=False,
                na=False,
                regex=False
            )
        ]

    if price_range is not None:
        results = results[
            results["price_range"] == price_range
        ]

    if min_rating is not None:
        results = results[
            results["rating_value"] >= min_rating
        ]

    # 2. If the requested city is missing, use OpenStreetMap.

    if city and results.empty:

        try:
            discovery = await (
                global_restaurant_service.discover_by_preferences(
                    preferences={
                        "city": city
                    },
                    limit=100
                )
            )

        except Exception:
            logger.exception(
                "Global restaurant discovery failed for %s",
                city
            )

            discovery = {
                "success": False,
                "recommendations": []
            }

        if discovery.get("success"):

            global_results = discovery.get(
                "recommendations",
                []
            )

            # Apply restaurant name and cuisine filters.
            if q:
                global_results = [
                    item for item in global_results
                    if q.lower() in (
                        item.get("restaurant_name") or ""
                    ).lower()
                    or q.lower() in (
                        item.get("cuisine_text") or ""
                    ).lower()
                ]

            if cuisine:
                global_results = [
                    item for item in global_results
                    if cuisine.lower() in (
                        item.get("cuisine_text") or ""
                    ).lower()
                ]

            # Convert OSM records to the existing frontend format.
            restaurants = []

            for item in global_results:

                address = item.get("address") or {}

                restaurants.append({
                    "restaurant_id": item["restaurant_id"],
                    "restaurant_name": item["restaurant_name"],
                    "cuisine_text": item.get(
                        "cuisine_text",
                        "Not specified"
                    ),
                    "city_clean": (
                        item.get("city_clean")
                        or city
                    ),
                    "locality_clean": address.get("locality"),
                    "rating_value": None,
                    "has_rating": False,
                    "price_range": None,
                    "budget_category": "Not available",
                    "average_cost_for_two": None,
                    "latitude": item.get("latitude"),
                    "longitude": item.get("longitude"),
                    "phone": item.get("phone"),
                    "website": item.get("website"),
                    "opening_hours": item.get("opening_hours"),
                    "source": "OpenStreetMap",
                    "source_url": item.get("source_url")
                })

            # 3. Apply pagination.
            total = len(restaurants)

            start = (page - 1) * limit
            end = start + limit

            return {
                "status": "success",
                "total_results": total,
                "page": page,
                "limit": limit,
                "restaurants": restaurants[start:end],
                "source": "OpenStreetMap",
                "attribution": "© OpenStreetMap contributors",
                "message": (
                    "Global restaurant results. "
                    "Ratings and prices may not be available."
                )
            }

        return {
            "status": "success",
            "total_results": 0,
            "page": page,
            "limit": limit,
            "restaurants": [],
            "source": "OpenStreetMap",
            "message": discovery.get(
                "message",
                "No restaurants found for this location."
            )
        }

    # 4. Otherwise, return existing dataset results.

    total = len(results)

    start = (page - 1) * limit
    end = start + limit

    restaurants = dataframe_to_json_records(
        results.iloc[start:end]
    )

    return {
        "status": "success",
        "total_results": total,
        "page": page,
        "limit": limit,
        "restaurants": restaurants,
        "source": "Local Dataset"
    }


@router.get("/cities")
def search_cities(
    q: str = Query(..., min_length=3),
    limit: int = Query(default=10, ge=1, le=20)
):

    cities = (
        model_data["city_clean"]
        .dropna()
        .astype(str)
        .str.strip()
    )

    cities = cities[cities != ""]

    matching_cities = cities[
        cities.str.casefold().str.startswith(
            q.strip().casefold()
        )
    ]

    city_counts = matching_cities.value_counts().head(limit)

    suggestions = [
        {
            "city": str(city).title(),
            "value": str(city),
            "restaurant_count": int(count)
        }
        for city, count in city_counts.items()
    ]

    return {
        "suggestions": suggestions
    }
