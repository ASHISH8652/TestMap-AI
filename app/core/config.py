import os
from pathlib import Path
from dotenv import load_dotenv


# Find the main project directory
BASE_DIR = Path(__file__).resolve().parents[3]

# Load environment variables from the root .env file
load_dotenv(BASE_DIR / ".env")


class Settings:

    # Application configuration
    APP_NAME = os.getenv(
        "APP_NAME",
        "TasteMap AI"
    )

    APP_ENV = os.getenv(
        "APP_ENV",
        "development"
    )

    # Gemini AI configuration
    GEMINI_API_KEY = os.getenv(
        "GEMINI_API_KEY",
        ""
    )

    GEMINI_MODEL = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.8-flash"
    )

    # Gemini generation configuration
    GEMINI_MAX_OUTPUT_TOKENS = int(
        os.getenv("GEMINI_MAX_OUTPUT_TOKENS", "1024")
    )

    GEMINI_THINKING_LEVEL = os.getenv(
        "GEMINI_THINKING_LEVEL",
        "LOW"
    ).upper()

    # Frontend configuration
    FRONTEND_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "FRONTEND_ORIGINS",
            "http://localhost:5173"
        ).split(",")
        if origin.strip()
    ]

    # API configuration
    API_ACCESS_KEY = os.getenv(
        "API_ACCESS_KEY",
        ""
    )


settings = Settings()