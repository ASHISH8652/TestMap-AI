from fastapi import APIRouter, HTTPException, Query
from fastapi.encoders import jsonable_encoder

# from app.services.recommendation_service import model_data
from ..services.recommendation_service import model_data

router = APIRouter(
    prefix="/api/v1/restaurants",
    tags=["Restaurants"]
)


# Get restaurant listings
@router.get("/")
def get_restaurants(
    city: str = None,
    cuisine: str = None,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100)
):

    results = model_data.copy()

    # Filter by city
    if city:
        results = results[
            results["city"].astype(str).str.contains(
                city, case=False, na=False
            )
        ]

    # Filter by cuisine
    if cuisine:
        results = results[
            results["cuisine_text"].astype(str).str.contains(
                cuisine, case=False, na=False
            )
        ]

    # Calculate pagination
    total = len(results)
    start = (page - 1) * limit
    end = start + limit

    results = results.iloc[start:end]

    return {
        "status": "success",
        "total_restaurants": total,
        "page": page,
        "limit": limit,
        "restaurants": jsonable_encoder(
            results.to_dict(orient="records")
        )
    }


# Get individual restaurant details
@router.get("/{restaurant_id}")
def get_restaurant_details(restaurant_id: str):

    restaurant = model_data[
        model_data["restaurant_id"].astype(str)
        == str(restaurant_id)
    ]

    if restaurant.empty:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    return {
        "status": "success",
        "restaurant": jsonable_encoder(
            restaurant.iloc[0].to_dict()
        )
    }