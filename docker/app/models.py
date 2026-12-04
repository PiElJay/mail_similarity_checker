from pydantic import BaseModel  # BaseModel is used to define data validation models
from typing import Optional  # Optional type for fields that may be None

class EmailRequest(BaseModel):
    """
    Model for validating the input of an email similarity check request.
    
    Attributes:
        sender (str): The email address of the sender.
        subject (str): The subject of the email.
        body (str): The body content of the email.
    """
    sender: str  # Sender email address
    subject: str  # Email subject line
    body: str  # Main content or body of the email

class SimilarityResponse(BaseModel):
    """
    Model for structuring the response of an email similarity check.
    
    Attributes:
        found_similar (bool): Whether a similar email was found.
        email_id (Optional[str]): The ID of the similar email, if found.
        similarity_score (Optional[float]): The calculated similarity score, if applicable.
    """
    found_similar: bool  # True if a similar email exists, False otherwise
    email_id: Optional[str] = None  # ID of the similar email, if found
    similarity_score: Optional[float] = None  # Similarity score between the input and stored email

class EMLSimilarityResponse(SimilarityResponse):
    report_id: str
    similarity_percent: float | None = None
