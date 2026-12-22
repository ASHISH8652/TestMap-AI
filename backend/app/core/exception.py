import logging

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.responses import JSONResponse

logger = logging.getLogger(__name__)


def register_exception_handlers(app: FastAPI):

    # Handle HTTP errors such as 404 and 400
    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request, exc):

        return JSONResponse(
            status_code=exc.status_code,
            content={
                "status": "error",
                "message": str(exc.detail)
            },
            headers=exc.headers
        )

    # Handle invalid request parameters
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request, exc):

        return JSONResponse(
            status_code=422,
            content={
                "status": "error",
                "message": "Invalid request parameters.",
                "details": exc.errors()
            }
        )

    # Handle unexpected server errors
    @app.exception_handler(Exception)
    async def general_exception_handler(request, exc):

        logger.exception("Unexpected API error")

        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "message": "An unexpected server error occurred."
            }
        )