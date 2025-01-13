from app.utils import clean_html, cosine_similarity, string_similarity
from app.services.redis import get_all_emails_from_redis, save_email_to_redis
from sentence_transformers import SentenceTransformer

# Modello SentenceTransformer
MODEL_NAME = "paraphrase-MiniLM-L6-v2"
model = SentenceTransformer(MODEL_NAME)

# Pesi delle componenti
SENDER_WEIGHT = 0.2
SUBJECT_WEIGHT = 0.3
BODY_WEIGHT = 0.5
SIMILARITY_THRESHOLD = 0.7

def calculate_weighted_similarity(
    sender1: str, sender2: str, 
    subject1: str, subject2: str, 
    body1_embedding, body2_embedding, 
    body1: str, body2: str
) -> float:
    """
    Calcola la similarità pesata tra due email.
    """
    sender_similarity = string_similarity(sender1, sender2)
    subject_similarity = string_similarity(subject1, subject2)
    body_similarity_cosine = cosine_similarity(body1_embedding, body2_embedding)

    if body_similarity_cosine < 0.7:
        body_similarity_text = string_similarity(body1, body2)
        body_similarity = max(body_similarity_cosine, body_similarity_text)
    else:
        body_similarity = body_similarity_cosine

    total_similarity = (
        (sender_similarity * SENDER_WEIGHT) +
        (subject_similarity * SUBJECT_WEIGHT) +
        (body_similarity * BODY_WEIGHT)
    )
    return total_similarity

async def check_similarity_logic(email):
    """
    Logica principale per controllare la similarità delle email.
    """
    body_text = clean_html(email.body)
    body_embedding = model.encode(body_text)

    for email_id, email_data in get_all_emails_from_redis():
        similarity = calculate_weighted_similarity(
            email.sender, email_data["sender"],
            email.subject, email_data["subject"],
            body_embedding, email_data["embedding"],
            body_text, email_data["body"]
        )

        if similarity >= SIMILARITY_THRESHOLD:
            return {
                "found_similar": True,
                "email_id": email_id,
                "similarity_score": similarity
            }

    # Nessuna email simile trovata: salva l'email
    email_id = f"{email.sender}:{email.subject}"
    email_data = {
        "sender": email.sender,
        "subject": email.subject,
        "body": body_text,
        "embedding": body_embedding.tolist()
    }
    save_email_to_redis(email_id, email_data)

    return {"found_similar": False}
