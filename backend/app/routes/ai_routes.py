import json
import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, model_validator

from ..ai_assistant.gemini_client import generate_ai_response
from ..ai_assistant.preference_parser import parse_user_preferences
from ..ai_assistant.prompt_handler import build_restaurant_prompt

from ..services.recommendation_service import recommend_by_preferences
from ..services.global_restaurant_service import global_restaurant_service


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/ai",
    tags=["AI Assistant"]
)


# --------------------------------------------------
# PROFILE PREFERENCES
# --------------------------------------------------

class ProfilePreferences(BaseModel):

    cuisines: list[str] = Field(default_factory=list)

    city: str | None = None


# --------------------------------------------------
# AI REQUEST MODEL
# --------------------------------------------------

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
        le=90
    )

    longitude: float | None = Field(
        default=None,
        ge=-180,
        le=180
    )

    profile_preferences: ProfilePreferences | None = None

    @model_validator(mode="after")
    def validate_coordinates(self):

        if (self.latitude is None) != (self.longitude is None):

            raise ValueError(
                "Latitude and longitude must be provided together."
            )

        return self


# --------------------------------------------------
# LOCAL AI EXPLANATION
# --------------------------------------------------

def generate_local_explanation(preferences, recommendations):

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
            "Based on your preferences ("
            + "; ".join(criteria)
            + f"), I found {len(recommendations)} matching restaurant(s)."
        )

    else:

        parts.append(
            f"I found {len(recommendations)} restaurant(s) "
            "using the TasteMap AI recommendation engine."
        )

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
            f"{index}. {name}: " + ", ".join(details) + "."
        )

        parts.append(explanation)

    # Use accurate descriptions for external listings.

    if recommendations[0].get("source") == "OpenStreetMap":

        parts.append(
            "These restaurant listings are sourced from "
            "OpenStreetMap. Ratings and price information may "
            "not be available."
        )

    else:

        parts.append(
            "These suggestions are ranked using the TasteMap AI "
            "recommendation engine. Explore the restaurant details "
            "to learn more."
        )

    return "\n\n".join(parts)


# --------------------------------------------------
# APPLY SAVED PROFILE PREFERENCES
# --------------------------------------------------

def apply_profile_preferences(preferences, profile):

    if not profile:
        return preferences

    profile_cuisines = [
        cuisine.strip()
        for cuisine in profile.cuisines
        if cuisine.strip()
    ]

    profile_city = (
        profile.city.strip()
        if profile.city
        else None
    )

    # Explicit user request takes priority.

    if not preferences.get("cuisines") and profile_cuisines:

        preferences["cuisines"] = profile_cuisines

    if not preferences.get("city") and profile_city:

        preferences["city"] = profile_city

    return preferences


# --------------------------------------------------
# AI FOOD ASSISTANT ENDPOINT
# --------------------------------------------------

@router.post("/ask")
async def ask_ai_assistant(request: AIRequest):

    # Step 1: Extract preferences.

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
            detail="Unable to understand your request."
        ) from error

    # Step 2: Apply saved profile preferences.

    preferences = apply_profile_preferences(
        preferences,
        request.profile_preferences
    )

    # Step 3: Validate location requirements.

    if preferences.get("radius_km") is not None:

        if request.latitude is None or request.longitude is None:

            raise HTTPException(
                status_code=400,
                detail=(
                    "Your request includes a distance radius. "
                    "Please provide your latitude and longitude."
                )
            )

    # Step 4: Search existing TasteMap dataset first.

    recommendations = []

    recommendation_source = "TasteMap AI Dataset"
    discovery_status = "local_dataset"
    attribution = None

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
            "Local restaurant recommendation failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Restaurant recommendation failed."
        ) from error

    # Step 5: Use global discovery if local results are empty.

    if not recommendations and (
        preferences.get("city")
        or (
            request.latitude is not None
            and request.longitude is not None
        )
    ):

        logger.info(
            "No local restaurants found. Starting global discovery."
        )

        try:

            global_result = (
                await global_restaurant_service.discover_by_preferences(
                    preferences=preferences,
                    latitude=request.latitude,
                    longitude=request.longitude,
                    limit=request.top_n
                )
            )

            recommendations = global_result.get(
                "recommendations",
                []
            )

            recommendation_source = global_result.get(
                "source",
                "OpenStreetMap"
            )

            discovery_status = global_result.get(
                "status",
                "success"
            )

            attribution = global_result.get(
                "attribution"
            )

            if not global_result.get("success"):

                logger.warning(
                    "Global restaurant discovery failed: %s",
                    global_result.get("message")
                )

        except ValueError as error:

            raise HTTPException(
                status_code=400,
                detail=str(error)
            ) from error

        except Exception as error:

            logger.exception(
                "Global restaurant discovery failed"
            )

            raise HTTPException(
                status_code=502,
                detail=(
                    "Global restaurant discovery is currently "
                    "unavailable. Please try again later."
                )
            ) from error

    # Step 6: Prepare restaurant context.

    restaurant_context = json.dumps(
        recommendations,
        ensure_ascii=False,
        indent=2
    )

    # Step 7: Generate AI explanation.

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
                "AI explanation generated successfully"
            )

        except Exception:

            logger.warning(
                "Gemini unavailable. Using local explanation."
            )

            assistant_message = generate_local_explanation(
                preferences,
                recommendations
            )

    else:

        if discovery_status == "provider_error":

            assistant_message = (
                "Restaurant discovery is temporarily unavailable. "
                "Please try again later."
            )

        elif discovery_status == "location_not_found":

            assistant_message = (
                "I couldn't identify that location. "
                "Please check the city or location name."
            )

        elif discovery_status == "no_results":

            assistant_message = (
                "I couldn't find restaurants in that area. "
                "Try searching a nearby location."
            )

        else:

            assistant_message = (
                "Sorry, I couldn't find restaurants matching "
                "your preferences. Try changing your cuisine, "
                "city, rating or price range."
            )

    # Step 8: Return response.

    return {
        "success": True,
        "user_message": request.message,
        "preferences": preferences,
        "recommendation_count": len(recommendations),
        "recommendations": recommendations,
        "assistant_message": assistant_message,

        # Additional discovery information.

        "recommendation_source": recommendation_source,
        "discovery_status": discovery_status,
        "attribution": attribution
    }