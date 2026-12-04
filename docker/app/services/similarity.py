from base64 import b64encode
from hashlib import sha256

from sentence_transformers import SentenceTransformer

from app.models import EmailRequest
from app.services.redis import get_all_emails_from_redis, save_email_to_redis
from app.utils import clean_html, cosine_similarity, string_similarity

MODEL_NAME = "paraphrase-MiniLM-L6-v2"
model = SentenceTransformer(MODEL_NAME)

SENDER_WEIGHT = 0.2
SUBJECT_WEIGHT = 0.3
BODY_WEIGHT = 0.5
SIMILARITY_THRESHOLD = 0.7


def calculate_weighted_similarity(
    sender1: str, sender2: str,
    subject1: str, subject2: str,
    body1_embedding, body2_embedding,
    body1: str, body2: str,
) -> float:
    sender_similarity = string_similarity(sender1, sender2)
    subject_similarity = string_similarity(subject1, subject2)
    body_similarity = cosine_similarity(body1_embedding, body2_embedding)

    if body_similarity < 0.7:
        body_similarity = max(body_similarity, string_similarity(body1, body2))

    return float(
        sender_similarity * SENDER_WEIGHT
        + subject_similarity * SUBJECT_WEIGHT
        + body_similarity * BODY_WEIGHT
    )


async def check_similarity_logic(
    email: EmailRequest, *, raw_eml: bytes | None = None, body_is_html: bool = True
) -> dict:
    body_text = clean_html(email.body) if body_is_html else " ".join(email.body.split())
    body_embedding = model.encode(body_text)
    result = {"found_similar": False}
    best_score = SIMILARITY_THRESHOLD

    for email_id, stored_email in get_all_emails_from_redis():
        score = calculate_weighted_similarity(
            email.sender, stored_email["sender"],
            email.subject, stored_email["subject"],
            body_embedding, stored_email["embedding"],
            body_text, stored_email["body"],
        )
        if score < best_score or (result["found_similar"] and score == best_score):
            continue

        best_score = score
        result = {"found_similar": True, "email_id": email_id, "similarity_score": score}
        if raw_eml is None:
            return result

    report_data = {
        "sender": email.sender,
        "subject": email.subject,
        "body": body_text,
        "embedding": body_embedding.tolist(),
    }
    if raw_eml is None:
        report_id = f"{email.sender}:{email.subject}"
    else:
        report_id = f"eml:{sha256(raw_eml).hexdigest()}"
        report_data["eml_base64"] = b64encode(raw_eml).decode("ascii")
        result["report_id"] = report_id

    save_email_to_redis(report_id, report_data)
    return result
