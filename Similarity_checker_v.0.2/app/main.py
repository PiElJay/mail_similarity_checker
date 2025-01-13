from fastapi import FastAPI  # Import FastAPI for building the application
from app.routes import router  # Import the router containing all endpoints

# Initialize the FastAPI application with metadata
app = FastAPI(
    title="Email Similarity Checker",  # The title of the API displayed in the docs
    version="1.0.0"  # API version for tracking
)

# Include the router for managing application routes and endpoints
app.include_router(router)  # Links the router defined in `routes.py` to the application
