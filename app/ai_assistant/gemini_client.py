
import logging
import re
import time

from google import genai
from google.genai import types, errors

from ..core.config import settings

logger = logging.getLogger(__name__)

client = None

# Store Gemini quota cooldown in application memory.
_gemini_disabled_until = 0


if settings.GEMINI_API_KEY:
    client = genai.Client(api_key=settings.GEMINI_API_KEY)
else:
    logger.warning("Gemini API key is not configured.")


def generate_ai_response(prompt: str) -> str:
    global _gemini_disabled_until

    if client is None:
        raise RuntimeError("Gemini API key is not configured.")

    if not prompt or not prompt.strip():
        raise ValueError("Prompt cannot be empty.")

    # Check whether Gemini is in cooldown.
    remaining = _gemini_disabled_until - time.time()

    if remaining > 0:
        raise RuntimeError(
            f"Gemini quota cooldown active. "
            f"Retry in approximately {int(remaining / 60)} minutes."
        )

    max_attempts = 2

    for attempt in range(1, max_attempts + 1):

        try:
            response = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    max_output_tokens=settings.GEMINI_MAX_OUTPUT_TOKENS
                )
            )

            if not response.text:
                raise RuntimeError("Gemini returned an empty response.")

            logger.info(
                "Gemini response generated successfully using %s",
                settings.GEMINI_MODEL
            )

            return response.text.strip()

        except errors.APIError as error:

            status_code = getattr(error, "code", None)
            error_message = str(error).lower()

            # Detect exhausted daily quota.
            daily_quota_exhausted = (
                status_code == 429
                and (
                    "per day" in error_message
                    or "perday" in error_message
                    or "daily" in error_message
                )
            )

            if daily_quota_exhausted:

                match = re.search(
                    r"retryDelay['\"]?\s*:\s*['\"](\d+)s",
                    str(error)
                )

                cooldown_seconds = (
                    int(match.group(1))
                    if match
                    else 24 * 60 * 60
                )

                _gemini_disabled_until = (
                    time.time() + cooldown_seconds
                )

                logger.error(
                    "Gemini daily quota exhausted. "
                    "API calls paused for %s seconds.",
                    cooldown_seconds
                )

                raise RuntimeError(
                    "Gemini daily quota exhausted. "
                    "Using local recommendation fallback."
                ) from error

            # Retry temporary server errors.
            if status_code in (429, 500, 502, 503, 504):

                if attempt < max_attempts:

                    wait_time = 2 ** attempt

                    logger.warning(
                        "Gemini temporarily unavailable. "
                        "Attempt %s/%s. Retrying in %s seconds.",
                        attempt,
                        max_attempts,
                        wait_time
                    )

                    time.sleep(wait_time)
                    continue

            logger.exception("Gemini API request failed.")
            raise

    raise RuntimeError("Gemini request failed.")
