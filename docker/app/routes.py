from email import policy
from email.parser import BytesParser
from typing import Annotated

from fastapi import APIRouter, Body, HTTPException

from app.models import EMLSimilarityResponse, EmailRequest, SimilarityResponse
from app.services.similarity import check_similarity_logic

router = APIRouter()


@router.post("/check-similarity", response_model=SimilarityResponse)
async def check_similarity(email: EmailRequest):
    return await check_similarity_logic(email)


@router.post("/check-eml", response_model=EMLSimilarityResponse)
async def check_eml(raw_eml: Annotated[bytes, Body(media_type="message/rfc822")]):
    message = BytesParser(policy=policy.default).parsebytes(raw_eml)
    body = message.get_body(preferencelist=("plain", "html"))
    sender = str(message.get("From", "")).strip()
    if not sender or body is None:
        raise HTTPException(status_code=422, detail="Provide an .eml with a From header and a text body")

    try:
        body_text = body.get_content(errors="replace")
    except LookupError:
        body_text = (body.get_payload(decode=True) or b"").decode("utf-8", errors="replace")

    report = EmailRequest(sender=sender, subject=str(message.get("Subject", "")), body=body_text)
    result = await check_similarity_logic(
        report, raw_eml=raw_eml, body_is_html=body.get_content_subtype() == "html"
    )
    score = result.get("similarity_score")
    return EMLSimilarityResponse(
        **result,
        similarity_percent=round(float(score) * 100, 2) if score is not None else None,
    )


@router.get("/health")
async def health_check():
    return {"status": "ok"}
