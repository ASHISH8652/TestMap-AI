import numpy as np
import pandas as pd

from .recommendation_service import model_data


def find_nearby_restaurants(
    latitude: float,
    longitude: float,
    radius_km: float = 5,
    limit: int = 20
):

    # Work with a copy of the restaurant dataset
    results = model_data.copy()

    # Remove records without usable coordinates
    results["latitude"] = pd.to_numeric(
        results["latitude"], errors="coerce"
    )

    results["longitude"] = pd.to_numeric(
        results["longitude"], errors="coerce"
    )

    results = results.dropna(
        subset=["latitude", "longitude"]
    )

    results = results[
        results["latitude"].between(-90, 90)
        & results["longitude"].between(-180, 180)
        & ~(
            (results["latitude"] == 0)
            & (results["longitude"] == 0)
        )
    ].copy()

    # Convert degrees into radians
    user_lat = np.radians(latitude)
    user_lon = np.radians(longitude)

    restaurant_lat = np.radians(results["latitude"])
    restaurant_lon = np.radians(results["longitude"])

    # Haversine distance calculation
    delta_lat = restaurant_lat - user_lat
    delta_lon = restaurant_lon - user_lon

    a = (
        np.sin(delta_lat / 2) ** 2
        + np.cos(user_lat)
        * np.cos(restaurant_lat)
        * np.sin(delta_lon / 2) ** 2
    )

    a = np.clip(a, 0, 1)

    c = 2 * np.arcsin(np.sqrt(a))

    earth_radius_km = 6371

    results["distance_km"] = earth_radius_km * c

    # Filter by requested radius
    results = results[
        results["distance_km"] <= radius_km
    ]

    # Sort nearest restaurants first
    results = results.sort_values(
        by="distance_km"
    )

    return results.head(limit)