import copy
import json
import logging
import re

from .gemini_client import generate_ai_response


logger = logging.getLogger(__name__)


# --------------------------------------------------
# PREFERENCE EXTRACTION SCHEMA
# --------------------------------------------------

PREFERENCE_SCHEMA = """
You are a restaurant preference extraction system.

Extract preferences from the user's message.

Return ONLY valid JSON with these fields:

{
    "cuisines": [],
    "city": null,
    "max_price_range": null,
    "min_rating": null,
    "radius_km": null,
    "dietary_preferences": [],
    "sort_by": "relevance"
}

Rules:
- Extract only explicitly mentioned preferences.
- Never invent a cuisine.
- Preserve complete location names, including city,
  state, province and country when mentioned.
- Do not guess numerical price ranges from words like cheap,
  affordable, budget-friendly, or inexpensive.
- Price range must be an integer from 1 to 4.
- Minimum rating must be between 0 and 5.
- Radius must be in kilometres.
- sort_by must be relevance, rating, or popularity.
- Return valid JSON only. No Markdown or explanations.
"""


# --------------------------------------------------
# DEFAULT PREFERENCES
# --------------------------------------------------

DEFAULT_PREFERENCES = {
    "cuisines": [],
    "city": None,
    "max_price_range": None,
    "min_rating": None,
    "radius_km": None,
    "dietary_preferences": [],
    "sort_by": "relevance"
}


# --------------------------------------------------
# KNOWN CUISINES
# --------------------------------------------------

KNOWN_CUISINES = [
    "north indian",
    "south indian",
    "indian",
    "japanese",
    "chinese",
    "italian",
    "mexican",
    "thai",
    "korean",
    "french",
    "american",
    "mediterranean",
    "continental",
    "seafood",
    "mughlai",
    "bengali",
    "odia",
    "rajasthani",
    "punjabi",
    "goan",
    "vietnamese",
    "lebanese",
    "greek",
    "spanish",
    "turkish",
    "indonesian",
    "malaysian",
    "nepalese",
    "middle eastern"
]


# --------------------------------------------------
# LOCATION EXTRACTION
# --------------------------------------------------

def extract_location(user_message: str) -> str | None:
    """
    Extract complete locations, including city,
    state, province and country.

    Examples:
    Puri, Odisha, India
    Paris, France
    Tokyo, Japan
    New York, USA
    """

    location_match = re.search(
        r"\b(?:in|at|near|around)\s+"
        r"([a-zA-Z][a-zA-Z\s,.-]*?)"
        r"(?=\s+(?:with|where|having|and|above|below|under|"
        r"over|within|less|more|rated|rating|price|budget|"
        r"serving|that|which)\b|[?.!]|$)",
        user_message,
        re.IGNORECASE
    )

    if not location_match:
        return None

    location = location_match.group(1).strip(" ,.")

    return location if location else None


# --------------------------------------------------
# LOCAL PREFERENCE EXTRACTION
# --------------------------------------------------

def extract_local_preferences(user_message: str) -> dict:
    """
    Extract restaurant preferences using Python only.
    Works without the Gemini API.
    """

    message = user_message.lower().strip()

    preferences = copy.deepcopy(DEFAULT_PREFERENCES)

    # 1. Extract cuisines.

    for cuisine in KNOWN_CUISINES:

        pattern = r"\b" + re.escape(cuisine) + r"\b"

        if re.search(pattern, message):

            preferences["cuisines"].append(
                cuisine.title()
            )

    # 2. Extract complete location.

    city = extract_location(user_message)

    if city:

        preferences["city"] = city

    # 3. Extract explicit price range (1 to 4).

    price_match = re.search(
        r"\b(?:price\s*)?(?:range|level)\s*(?:of\s*)?([1-4])\b"
        r"|\bprice\s*([1-4])\b",
        message
    )

    if price_match:

        value = (
            price_match.group(1)
            or price_match.group(2)
        )

        preferences["max_price_range"] = int(value)

    # 4. Extract minimum rating.

    rating_match = re.search(
        r"\b(?:rating|rated|ratings?)\s*"
        r"(?:above|over|at least|minimum of|min(?:imum)?)?\s*"
        r"([0-5](?:\.\d+)?)\b"
        r"|\b(?:above|over|at least)\s+"
        r"([0-5](?:\.\d+)?)\s*(?:stars?|rating)?\b",
        message
    )

    if rating_match:

        value = (
            rating_match.group(1)
            or rating_match.group(2)
        )

        preferences["min_rating"] = float(value)

    # 5. Extract distance in kilometres.

    radius_match = re.search(
        r"\b(?:within|under|less than|radius of|"
        r"distance of)?\s*(\d+(?:\.\d+)?)\s*"
        r"(?:km|kms|kilomet(?:er|re)s?)\b",
        message
    )

    if radius_match:

        radius = float(radius_match.group(1))

        if 0 < radius <= 100:

            preferences["radius_km"] = radius

    # 6. Extract dietary preferences.

    dietary_keywords = {

        "vegetarian": ["vegetarian", "veg"],

        "vegan": ["vegan"],

        "non-vegetarian": [
            "non-vegetarian",
            "non vegetarian",
            "non-veg"
        ],

        "halal": ["halal"],

        "gluten-free": [
            "gluten-free",
            "gluten free"
        ],

        "dairy-free": [
            "dairy-free",
            "dairy free"
        ],

        "jain": ["jain"],

        "keto": ["keto"]
    }

    for preference, keywords in dietary_keywords.items():

        for keyword in keywords:

            if re.search(
                r"\b" + re.escape(keyword) + r"\b",
                message
            ):

                preferences["dietary_preferences"].append(
                    preference
                )

                break

    # 7. Extract sorting preference.

    if re.search(
        r"\b(top rated|highest rated|best rated|"
        r"highest rating|sort by rating)\b",
        message
    ):

        preferences["sort_by"] = "rating"

    elif re.search(
        r"\b(popular|most popular|popularity)\b",
        message
    ):

        preferences["sort_by"] = "popularity"

    return preferences


# --------------------------------------------------
# VALIDATE PREFERENCES
# --------------------------------------------------

def validate_preferences(preferences: dict) -> dict:
    """
    Validate and normalize extracted preferences.
    """

    if not isinstance(preferences, dict):

        raise ValueError(
            "Invalid preference format."
        )

    result = copy.deepcopy(DEFAULT_PREFERENCES)

    result.update(preferences)

    if not isinstance(result["cuisines"], list):

        result["cuisines"] = []

    if not isinstance(result["dietary_preferences"], list):

        result["dietary_preferences"] = []

    if not isinstance(result["city"], str):

        result["city"] = None

    # Validate price range.

    value = result["max_price_range"]

    if value is not None:

        try:

            number = int(value)

            if isinstance(value, bool) or number not in [1, 2, 3, 4]:

                result["max_price_range"] = None

            else:

                result["max_price_range"] = number

        except (ValueError, TypeError):

            result["max_price_range"] = None

    # Validate minimum rating.

    value = result["min_rating"]

    if value is not None:

        try:

            rating = float(value)

            result["min_rating"] = (
                rating if 0 <= rating <= 5 else None
            )

        except (ValueError, TypeError):

            result["min_rating"] = None

    # Validate radius.

    value = result["radius_km"]

    if value is not None:

        try:

            radius = float(value)

            result["radius_km"] = (
                radius if 0 < radius <= 100 else None
            )

        except (ValueError, TypeError):

            result["radius_km"] = None

    # Validate sorting.

    if result["sort_by"] not in [
        "relevance",
        "rating",
        "popularity"
    ]:

        result["sort_by"] = "relevance"

    return result


# --------------------------------------------------
# MAIN PREFERENCE PARSER
# --------------------------------------------------

def parse_user_preferences(user_message: str) -> dict:
    """
    First attempt: Gemini preference extraction.

    If Gemini is unavailable or quota is exhausted,
    use the local Python preference extractor.

    Complete location extraction is applied in both cases.
    """

    if not user_message or not user_message.strip():

        raise ValueError(
            "User message cannot be empty."
        )

    prompt = f"""
{PREFERENCE_SCHEMA}

USER MESSAGE:

{user_message}

Extract the preferences and return valid JSON only.
"""

    try:

        response = generate_ai_response(prompt)

        if not response:

            raise ValueError(
                "Gemini returned an empty response."
            )

        response = response.strip()

        # Remove Markdown formatting if present.

        if response.startswith("```"):

            response = re.sub(
                r"^```(?:json)?\s*|\s*```$",
                "",
                response,
                flags=re.IGNORECASE
            ).strip()

        preferences = validate_preferences(
            json.loads(response)
        )

        # Preserve the complete explicitly mentioned location.

        detected_location = extract_location(
            user_message
        )

        if detected_location:

            preferences["city"] = detected_location

        return validate_preferences(preferences)

    except Exception as error:

        logger.warning(
            "Gemini preference extraction unavailable. "
            "Using local Python parser. Reason: %s",
            error
        )

        preferences = extract_local_preferences(
            user_message
        )

        return validate_preferences(preferences)