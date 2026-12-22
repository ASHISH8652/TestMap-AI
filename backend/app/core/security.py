import secrets

from fastapi import Header, HTTPException, status

from .config import settings


def verify_api_key(
    x_api_key: str = Header(default=None)
):
    """
    Verify API key for protected endpoints.
    """

    # Ensure a server-side API key is configured
    if not settings.API_ACCESS_KEY:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="API authentication is not configured."
        )

    # Check whether the provided key is valid
    if not x_api_key or not secrets.compare_digest(
        x_api_key,
        settings.API_ACCESS_KEY
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key."
        )

    return True