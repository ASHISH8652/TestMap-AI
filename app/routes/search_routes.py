
import numpy as np

from fastapi import APIRouter, Query
from fastapi.encoders import jsonable_encoder

from ..services.location_service import find_nearby_restaurants
from ..services.recommendation_service import model_data


# Create API router
router = APIRouter(
    prefix="/api/v1/search",
    tags=["Restaurant Search"]
)


# Convert DataFrame into JSON-compatible records
def dataframe_to_json_records(results):

    # Replace positive and negative infinity with NaN
    results = results.replace(
        [np.inf, -np.inf],
        np.nan
    )

    # Convert NaN values into None (JSON null)
    results = results.astype(object).where(
        results.notna(),
        None
    )

    # Convert DataFrame into dictionary records
    return jsonable_encoder(
        results.to_dict(orient="records")
    )


# Search restaurants using filters
@router.get("/restaurants")
def search_restaurants(
    q: str | None = None,
    city: str | None = None,
    cuisine: str | None = None,
    price_range: int | None = Query(default=None, ge=1, le=4),
    min_rating: float | None = Query(default=None, ge=0, le=5),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100)
):

    # Create a copy of the recommendation dataset
    results = model_data.copy()

    # Search by restaurant name
    if q:
        results = results[
            results["restaurant_name"].astype(str).str.contains(
                q,
                case=False,
                na=False,
                regex=False
            )
        ]

    # Filter by city
    if city:
        results = results[
            results["city_clean"].astype(str).str.contains(
                city,
                case=False,
                na=False,
                regex=False
            )
        ]

    # Filter by cuisine
    if cuisine:
        results = results[
            results["cuisine_text"].astype(str).str.contains(
                cuisine,
                case=False,
                na=False,
                regex=False
            )
        ]

    # Filter by price range
    if price_range is not None:
        results = results[
            results["price_range"] == price_range
        ]

    # Filter by minimum rating
    if min_rating is not None:
        results = results[
            results["rating_value"] >= min_rating
        ]

    # Calculate total matching restaurants
    total = len(results)

    # Apply pagination
    start = (page - 1) * limit
    end = start + limit

    results = results.iloc[start:end]

    # Convert results into JSON-compatible records
    restaurant_records = dataframe_to_json_records(results)

    return {
        "status": "success",
        "total_results": total,
        "page": page,
        "limit": limit,
        "restaurants": restaurant_records
    }


# Find restaurants near a selected location
@router.get("/nearby")
def get_nearby_restaurants(
    latitude: float = Query(ge=-90, le=90),
    longitude: float = Query(ge=-180, le=180),
    radius_km: float = Query(default=5, gt=0, le=100),
    limit: int = Query(default=20, ge=1, le=100)
):

    # Find nearby restaurants
    results = find_nearby_restaurants(
        latitude=latitude,
        longitude=longitude,
        radius_km=radius_km,
        limit=limit
    )

    # Convert results into JSON-compatible records
    restaurant_records = dataframe_to_json_records(results)

    return {
        "status": "success",
        "search_location": {
            "latitude": latitude,
            "longitude": longitude
        },
        "search_radius_km": radius_km,
        "total_results": len(restaurant_records),
        "restaurants": restaurant_records
    }
