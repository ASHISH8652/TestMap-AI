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

    # Convert results into JSON-compatible records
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


# City autocomplete using the real restaurant dataset
@router.get("/cities")
def search_cities(
    q: str = Query(..., min_length=3),
    limit: int = Query(default=10, ge=1, le=20)
):

    # Get actual city names from the dataset
    cities = (
        model_data["city_clean"]
        .dropna()
        .astype(str)
        .str.strip()
    )

    # Remove empty city names
    cities = cities[cities != ""]

    # Match cities beginning with the entered letters
    matching_cities = cities[
        cities.str.casefold().str.startswith(
            q.strip().casefold()
        )
    ]

    # Count restaurants in each matching city
    city_counts = matching_cities.value_counts().head(limit)

    # Prepare city suggestions
    suggestions = [
        {
            "city": str(city).title(),
            "value": str(city),
            "restaurant_count": int(count)
        }
        for city, count in city_counts.items()
    ]

    return {"suggestions": suggestions}