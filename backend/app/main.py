from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
# from backend.app.routes.recommendation_routes import router as recommendation_router 
# from backend.app.routes.restaurant_routes import router as restaurant_router
from .routes.recommendation_routes import router as recommendation_router
from .routes.restaurant_routes import router as restaurant_router
from .routes.search_routes import router as search_router
from .core.exception import register_exception_handlers
from .routes.ai_routes import router as ai_router
# Create FastAPI application
app = FastAPI(
    title="TasteMap AI API",
    description="AI-powered Restaurant Discovery and Recommendation System",
    version="1.0.0"
)
from fastapi.middleware.cors import CORSMiddleware

from .core.config import settings

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in settings.FRONTEND_ORIGINS
        if origin.strip()
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "Authorization", "X-API-Key"],
)
# Register exception handlers


# # Allow frontend communication
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  # Restrict this before production deployment
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# Register recommendation API
app.include_router(ai_router)
app.include_router(recommendation_router)
app.include_router(restaurant_router)
app.include_router(search_router)
register_exception_handlers(app)
# Root API endpoint
@app.get("/")
def home():
    return {
        "project": "TasteMap AI",
        "message": "Welcome to TasteMap AI Backend!",
        "status": "Running"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "backend": "FastAPI",
        "project": "TasteMap AI"
    }

# Display all registered API routes
# Display registered API endpoints
print("\nRegistered API Endpoints:")
print(list(app.openapi()["paths"].keys()))