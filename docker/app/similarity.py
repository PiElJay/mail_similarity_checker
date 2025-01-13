from app.utils import clean_html, cosine_similarity, string_similarity  # Import utility functions
from app.services.redis import get_all_emails_from_redis, save_email_to_redis  # Redis operations
from sentence_transformers import SentenceTransformer  # For generating text embeddings

# Initialize the SentenceTransformer model
MODEL_NAME = "paraphrase-MiniLM-L6-v2"  # Pre-trained model name
model = SentenceTransformer(MODEL_NAME)  # Load the model into memory

# Weights for calculating the overall similarity score
SENDER_WEIGHT = 0.2  # Weight assigned to sender similarity
SUBJECT_WEIGHT = 0.3  # Weight assigned to subject similarity
BODY_WEIGHT = 0.5  # Weight assigned to body similarity
SIMILARITY_THRESHOLD = 0.7  # Minimum similarity score to consider emails as similar

def calculate_weighted_similarity(
    sender1: str, sender2: str,
    subject1: str, subject2: str,
    body1_embedding, body2_embedding,
    body1: str, body2: str
) -> float:
    """
    Calculates the weighted similarity between two emails based on sender, subject, and body.

    Args:
        sender1 (str): Sender of the first email.
        sender2 (str): Sender of the second email.
        subject1 (str): Subject of the first email.
        subject2 (str): Subject of the second email.
        body1_embedding: Embedding of the first email's body (vector).
        body2_embedding: Embedding of the second email's body (vector).
        body1 (str): Text content of the first email's body.
        body2 (str): Text content of the second email's body.

    Returns:
        float: Weighted similarity score (value between 0 and 1).
    """
    # Calculate string similarity for sender and subject
    sender_similarity = string_similarity(sender1, sender2)
    subject_similarity = string_similarity(subject1, subject2)

    # Calculate body similarity using cosine similarity
    body_similarity_cosine = cosine_similarity(body1_embedding, body2_embedding)

    # Fallback to string similarity if cosine similarity is below a threshold
    if body_similarity_cosine < 0.7:
        body_similarity_text = string_similarity(body1, body2)
        body_similarity = max(body_similarity_cosine, body_similarity_text)
    else:
        body_similarity = body_similarity_cosine

    # Compute the total weighted similarity score
    total_similarity = (
        (sender_similarity * SENDER_WEIGHT) +
        (subject_similarity * SUBJECT_WEIGHT) +
        (body_similarity * BODY_WEIGHT)
    )
    return total_similarity

async def check_similarity_logic(email):
    """
    Core logic for checking the similarity of a given email against stored emails in Redis.

    Args:
        email: The incoming email object containing sender, subject, and body.

    Returns:
        dict: A response indicating whether a similar email was found, along with details.
    """
    # Clean the email body to remove unnecessary HTML content
    body_text = clean_html(email.body)

    # Generate an embedding for the cleaned body text
    body_embedding = model.encode(body_text)

    # Fetch all stored emails from Redis
    for email_id, email_data in get_all_emails_from_redis():
        # Calculate similarity between the incoming email and a stored email
        similarity = calculate_weighted_similarity(
            email.sender, email_data["sender"],  # Sender similarity
            email.subject, email_data["subject"],  # Subject similarity
            body_embedding, email_data["embedding"],  # Cosine similarity of body embeddings
            body_text, email_data["body"]  # Text-based similarity of body content
        )

        # If similarity exceeds the threshold, return a match
        if similarity >= SIMILARITY_THRESHOLD:
            return {
                "found_similar": True,  # Indicates a match was found
                "email_id": email_id,  # The ID of the similar email
                "similarity_score": similarity  # The calculated similarity score
            }

    # No similar email was found; save the new email in Redis
    email_id = f"{email.sender}:{email.subject}"  # Create a unique key for the email
    email_data = {
        "sender": email.sender,  # Sender email address
        "subject": email.subject,  # Subject of the email
        "body": body_text,  # Cleaned email body content
        "embedding": body_embedding.tolist()  # Convert embedding to a serializable format
    }
    save_email_to_redis(email_id, email_data)  # Store the email in Redis

    # Return a response indicating no match was found
    return {"found_similar": False}
