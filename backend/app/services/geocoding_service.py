import asyncio
import time
from typing import Optional

import httpx


class GeocodingService:

    BASE_URL = "https://nominatim.openstreetmap.org/search"

    USER_AGENT = "TasteMapAI/1.0"

    REQUEST_TIMEOUT = 15.0

    CACHE_DURATION = 86400  # 24 hours

    def __init__(self):

        self.cache = {}

        self.last_request_time = 0.0

        self.request_lock = asyncio.Lock()

    async def geocode_location(
        self,
        location: str
    ) -> Optional[dict]:

        if not location or not location.strip():
            return None

        location = location.strip()

        cache_key = location.lower()

        # Check cache
        cached = self.cache.get(cache_key)

        if cached:

            result, timestamp = cached

            if time.time() - timestamp < self.CACHE_DURATION:
                return result

        params = {
            "q": location,
            "format": "jsonv2",
            "limit": 1,
            "addressdetails": 1
        }

        headers = {
            "User-Agent": self.USER_AGENT
        }

        try:

            # Respect Nominatim's public rate limit.
            async with self.request_lock:

                elapsed = time.monotonic() - self.last_request_time

                if elapsed < 1.0:
                    await asyncio.sleep(1.0 - elapsed)

                async with httpx.AsyncClient(
                    timeout=self.REQUEST_TIMEOUT,
                    headers=headers
                ) as client:

                    response = await client.get(
                        self.BASE_URL,
                        params=params
                    )

                    self.last_request_time = time.monotonic()

                    response.raise_for_status()

                    data = response.json()

            if not data:
                return None

            result = data[0]

            coordinates = {
                "latitude": float(result["lat"]),
                "longitude": float(result["lon"]),
                "display_name": result.get("display_name", ""),
                "address": result.get("address", {}),
                "source": "OpenStreetMap"
            }

            # Save result in memory
            self.cache[cache_key] = (
                coordinates,
                time.time()
            )

            return coordinates

        except httpx.TimeoutException:

            print("Geocoding request timed out.")

            return None

        except httpx.HTTPStatusError as error:

            print(
                f"Geocoding API error: "
                f"{error.response.status_code}"
            )

            return None

        except (httpx.HTTPError, ValueError, KeyError) as error:

            print(f"Geocoding error: {error}")

            return None


# Shared service instance
geocoding_service = GeocodingService()