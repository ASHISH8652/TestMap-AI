
import json
import joblib
import pandas as pd

from pathlib import Path
from sklearn.metrics.pairwise import cosine_similarity


# Locate backend directory
BACKEND_DIR = Path(__file__).resolve().parents[2]

# Model directory
MODEL_DIR = BACKEND_DIR / "models" / "recommendation"


# Load saved ML models
vectorizer = joblib.load(
    MODEL_DIR / "tfidf_vectorizer.joblib"
)

knn_model = joblib.load(
    MODEL_DIR / "knn_model.joblib"
)


# Load recommendation dataset
model_data = pd.read_csv(
    MODEL_DIR / "recommendation_data.csv"
)


# Recreate TF-IDF matrix
cuisine_matrix = vectorizer.transform(
    model_data["cuisine_text"].fillna("")
)


# Load model configuration
with open(MODEL_DIR / "model_config.json", "r") as file:
    model_config = json.load(file)


# Existing restaurant-to-restaurant recommendation
def recommend_restaurants(restaurant_id, top_n=5):

    restaurant_index = model_data[
        model_data["restaurant_id"].astype(str)
        == str(restaurant_id)
    ].index

    if len(restaurant_index) == 0:
        return pd.DataFrame()

    index = restaurant_index[0]

    distances, indices = knn_model.kneighbors(
        cuisine_matrix[index],
        n_neighbors=min(top_n + 1, len(model_data))
    )

    recommendations = []

    for distance, idx in zip(distances[0], indices[0]):

        if idx == index:
            continue

        recommendations.append({
            "restaurant_id": model_data.iloc[idx]["restaurant_id"],
            "restaurant_name": model_data.iloc[idx]["restaurant_name"],
            "cuisines": model_data.iloc[idx]["cuisine_text"],
            "similarity_score": round(float(1 - distance), 4)
        })

        if len(recommendations) >= top_n:
            break

    return pd.DataFrame(recommendations)


# Preference-based restaurant recommendation
def recommend_by_preferences(
    preferences,
    top_n=5,
    latitude=None,
    longitude=None
):

    results = model_data.copy()

    # 1. Filter by city
    city = preferences.get("city")

    if city:
        results = results[
            results["city_clean"].fillna("").str.lower()
            == city.strip().lower()
        ]

    # 2. Filter by minimum rating
    min_rating = preferences.get("min_rating")

    if min_rating is not None:

        results = results[
            results["has_rating"].eq(True)
            & (
                pd.to_numeric(
                    results["rating_value"],
                    errors="coerce"
                ) >= float(min_rating)
            )
        ]

    # 3. Filter by maximum price range
    max_price_range = preferences.get("max_price_range")

    if max_price_range is not None:

        results = results[
            pd.to_numeric(
                results["price_range"],
                errors="coerce"
            ) <= int(max_price_range)
        ]

    if results.empty:
        return pd.DataFrame()

    # 4. Apply location-based filtering when radius is requested
    radius_km = preferences.get("radius_km")

    if radius_km is not None:

        # Both coordinates are required for distance calculation.
        if latitude is None or longitude is None:
            raise ValueError(
                "Your request includes a distance radius. "
                "Please provide your latitude and longitude."
            )

        # Validate coordinates.
        latitude = float(latitude)
        longitude = float(longitude)

        if not -90 <= latitude <= 90:
            raise ValueError("Latitude must be between -90 and 90.")

        if not -180 <= longitude <= 180:
            raise ValueError("Longitude must be between -180 and 180.")

        # Import locally to prevent circular imports.
        from .location_service import find_nearby_restaurants

        # Get all restaurants inside the requested radius.
        nearby_results = find_nearby_restaurants(
            latitude=latitude,
            longitude=longitude,
            radius_km=float(radius_km),
            limit=len(model_data)
        )

        if nearby_results.empty:
            return pd.DataFrame()

        # Keep only restaurants that satisfy both preference
        # filters and geographical distance filtering.
        results = results.loc[
            results.index.intersection(nearby_results.index)
        ].copy()

        if results.empty:
            return pd.DataFrame()

        # Add calculated geographical distance.
        results["distance_km"] = (
            nearby_results["distance_km"].reindex(results.index)
        )

    # 5. Generate cuisine query
    requested_cuisines = preferences.get("cuisines", [])

    cuisine_query = " ".join(requested_cuisines)

    if cuisine_query.strip():

        query_vector = vectorizer.transform([cuisine_query])

        # Calculate similarity against all restaurants.
        all_similarities = cosine_similarity(
            query_vector,
            cuisine_matrix
        ).flatten()

        # Keep similarity scores for filtered restaurants.
        results = results.copy()

        results["similarity_score"] = [
            float(all_similarities[idx])
            for idx in results.index
        ]

    else:
        results = results.copy()
        results["similarity_score"] = 0.0

    # 6. Normalize rating and popularity
    results["rating_normalized"] = pd.to_numeric(
        results["rating_normalized"],
        errors="coerce"
    ).fillna(0)

    results["popularity_score"] = pd.to_numeric(
        results["popularity_score"],
        errors="coerce"
    ).fillna(0)

    max_popularity = results["popularity_score"].max()

    if max_popularity > 0:
        popularity_normalized = (
            results["popularity_score"] / max_popularity
        )
    else:
        popularity_normalized = 0

    # 7. Calculate recommendation score
    results["recommendation_score"] = (
        0.70 * results["similarity_score"]
        + 0.20 * results["rating_normalized"]
        + 0.10 * popularity_normalized
    )

    # 8. Sort recommendations
    sort_by = preferences.get("sort_by", "relevance")

    # Use distance as a secondary sorting criterion
    # when location filtering is active.
    if sort_by == "rating":

        sort_columns = ["rating_value", "recommendation_score"]
        ascending = [False, False]

    elif sort_by == "popularity":

        sort_columns = ["popularity_score", "recommendation_score"]
        ascending = [False, False]

    else:

        sort_columns = ["recommendation_score"]
        ascending = [False]

    if "distance_km" in results.columns:
        sort_columns.append("distance_km")
        ascending.append(True)

    results = results.sort_values(
        by=sort_columns,
        ascending=ascending,
        na_position="last"
    )

    # 9. Select final result columns
    output_columns = [
        "restaurant_id",
        "restaurant_name",
        "cuisine_text",
        "city_clean",
        "rating_value",
        "price_range",
        "similarity_score",
        "recommendation_score"
    ]

    # Include distance only for location-based recommendations.
    if "distance_km" in results.columns:
        output_columns.append("distance_km")

    return (
        results[output_columns]
        .head(top_n)
        .reset_index(drop=True)
    )


print("TasteMap AI ML models loaded successfully!")
print("Restaurants available:", len(model_data))