from fastapi import APIRouter, HTTPException, Query
from fastapi.encoders import jsonable_encoder

from ..services.recommendation_service import recommend_restaurants

# Create API router
router = APIRouter(
    prefix="/api/v1/recommendations",
    tags=["Recommendations"]
)


# Get restaurant recommendations
@router.get("/{restaurant_id}")
def get_recommendations(
    restaurant_id: str,
    top_n: int = Query(default=5, ge=1, le=50)
):

    # Check whether restaurant ID is empty
    if not restaurant_id.strip():
        raise HTTPException(
            status_code=400,
            detail="Restaurant ID cannot be empty."
        )

    # Generate recommendations
    results = recommend_restaurants(
        restaurant_id=restaurant_id,
        top_n=top_n
    )

    # Check whether restaurant exists or recommendations are available
    if results is None or results.empty:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found or recommendations unavailable."
        )

    # Convert DataFrame into JSON-compatible records
    return {
        "status": "success",
        "restaurant_id": restaurant_id,
        "total_recommendations": len(results),
        "recommendations": jsonable_encoder(
            results.to_dict(orient="records")
        )
    }