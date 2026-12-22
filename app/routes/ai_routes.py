
import json
import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, model_validator

from ..ai_assistant.gemini_client import generate_ai_response
from ..ai_assistant.preference_parser import parse_user_preferences
from ..ai_assistant.prompt_handler import build_restaurant_prompt
from ..services.recommendation_service import recommend_by_preferences


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/ai",
    tags=["AI Assistant"]
)


class AIRequest(BaseModel):

    message: str = Field(
        ...,
        min_length=3,
        max_length=1000,
        description="User's restaurant discovery request"
    )

    top_n: int = Field(
        default=5,
        ge=1,
        le=20
    )

    latitude: float | None = Field(
        default=None,
        ge=-90,
        le=90,
        description="User's current latitude"
    )

    longitude: float | None = Field(
        default=None,
        ge=-180,
        le=180,
        description="User's current longitude"
    )

    @model_validator(mode="after")
    def validate_coordinates(self):

        if (self.latitude is None) != (self.longitude is None):
            raise ValueError(
                "Latitude and longitude must be provided together."
            )

        return self


def generate_local_explanation(preferences, recommendations):

    """
    Generate a factual restaurant explanation using Python.
    Works without Gemini API access.
    """

    if not recommendations:
        return (
            "I couldn't find restaurants matching your preferences. "
            "Try changing your cuisine, city, rating or price range."
        )

    parts = []

    cuisines = preferences.get("cuisines", [])
    city = preferences.get("city")
    min_rating = preferences.get("min_rating")
    max_price = preferences.get("max_price_range")
    radius = preferences.get("radius_km")

    criteria = []

    if cuisines:
        criteria.append(
            "cuisine: " + ", ".join(cuisines)
        )

    if city:
        criteria.append(
            f"location: {city}"
        )

    if min_rating is not None:
        criteria.append(
            f"minimum rating: {min_rating}/5"
        )

    if max_price is not None:
        criteria.append(
            f"price range: {max_price}"
        )

    if radius is not None:
        criteria.append(
            f"distance: within {radius} km"
        )

    if criteria:
        parts.append(
            "Based on your preferences (" +
            "; ".join(criteria) +
            "), I found "
            f"{len(recommendations)} matching restaurant(s)."
        )
    else:
        parts.append(
            f"I found {len(recommendations)} restaurant(s) "
            "using the TasteMap AI recommendation engine."
        )

    # Explain individual recommendations.
    for index, restaurant in enumerate(recommendations[:3], start=1):

        name = restaurant.get(
            "restaurant_name",
            "Unknown restaurant"
        )

        cuisine = restaurant.get(
            "cuisine_text",
            "Cuisine information unavailable"
        )

        location = restaurant.get(
            "city_clean",
            "Location unavailable"
        )

        rating = restaurant.get("rating_value")
        price = restaurant.get("price_range")
        score = restaurant.get("recommendation_score")
        distance = restaurant.get("distance_km")

        details = []

        if cuisine:
            details.append(f"serves {cuisine}")

        if rating is not None:
            details.append(f"has a rating of {rating}/5")

        if price is not None:
            details.append(f"has price range {price}")

        if location:
            details.append(f"is located in {location}")

        if distance is not None:
            details.append(
                f"is approximately {float(distance):.2f} km away"
            )

        explanation = (
            f"{index}. {name}: " +
            ", ".join(details) + "."
        )

        if score is not None:
            explanation += (
                f" Recommendation score: {float(score):.2f}."
            )

        parts.append(explanation)

    parts.append(
        "These suggestions are ranked using the TasteMap AI "
        "recommendation engine. You can explore the restaurant "
        "details below."
    )

    return "\n\n".join(parts)


@router.post("/ask")
def ask_ai_assistant(request: AIRequest):

    # Step 1: Extract user preferences.
    try:

        preferences = parse_user_preferences(
            request.message
        )

    except Exception as error:

        logger.exception(
            "Preference extraction failed"
        )

        raise HTTPException(
            status_code=502,
            detail="Unable to understand your request. Please try again."
        ) from error

    # Step 2: Check whether location is required.
    if preferences.get("radius_km") is not None:

        if request.latitude is None or request.longitude is None:

            raise HTTPException(
                status_code=400,
                detail=(
                    "Your request includes a distance radius. "
                    "Please provide your latitude and longitude."
                )
            )

    # Step 3: Generate restaurant recommendations using ML.
    try:

        recommendations_df = recommend_by_preferences(
            preferences=preferences,
            top_n=request.top_n,
            latitude=request.latitude,
            longitude=request.longitude
        )

        recommendations = json.loads(
            recommendations_df.to_json(
                orient="records"
            )
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except Exception as error:

        logger.exception(
            "Restaurant recommendation failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Restaurant recommendation failed."
        ) from error

    # Step 4: Prepare restaurant information for Gemini.
    restaurant_context = json.dumps(
        recommendations,
        ensure_ascii=False,
        indent=2
    )

    # Step 5: Generate personalized explanation.
    if recommendations:

        try:

            prompt = build_restaurant_prompt(
                user_message=request.message,
                restaurant_context=restaurant_context
            )

            assistant_message = generate_ai_response(
                prompt
            )

            logger.info(
                "Gemini explanation generated successfully"
            )

        except Exception:

            logger.warning(
                "Gemini unavailable. Generating local explanation."
            )

            assistant_message = generate_local_explanation(
                preferences,
                recommendations
            )

    else:

        assistant_message = (
            "Sorry, I couldn't find restaurants matching "
            "your preferences. Try changing your cuisine, "
            "city, rating or price range."
        )

    # Step 6: Return the final API response.
    return {
        "success": True,
        "user_message": request.message,
        "preferences": preferences,
        "recommendation_count": len(recommendations),
        "recommendations": recommendations,
        "assistant_message": assistant_message
    }
