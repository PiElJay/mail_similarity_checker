from fastapi import APIRouter, HTTPException  # Import APIRouter for route definitions and HTTPException for error handling
from app.models import EmailRequest, SimilarityResponse  # Import models for request validation and response structure
from app.services.similarity import check_similarity_logic  # Import the main similarity checking logic
from app.services.health import health_check_logic  # Import health check logic

# Initialize the router for handling application routes
router = APIRouter()

@router.post("/check-similarity", response_model=SimilarityResponse)
async def check_similarity(email: EmailRequest):
    """
    Endpoint to check the similarity of an email with previously stored ones.

    Args:
        email (EmailRequest): Input data containing sender, subject, and body of the email.

    Returns:
        SimilarityResponse: Result indicating whether a similar email exists.
    """
    try:
        # Process the email and check for similarity
        return await check_similarity_logic(email)
    except Exception as e:
        # Handle and propagate any server-side errors
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    """
    Endpoint to check the health status of the application.

    Returns:
        dict: A simple dictionary indicating the health status.
    """
    # Return the health check result from the corresponding service
    return health_check_logic()
