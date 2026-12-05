"""Fail-closed validation of model-generated editorial reviews."""

from typing import Any


DECISIONS = {"SKIP", "RESEARCH_MORE", "DRAFT_ONLY", "OPTED_IN_REPLY_CANDIDATE"}
SCORE_FIELDS = (
    "substance", "originality_information_gain", "conversation_value",
    "topical_fit", "source_reliability", "reply_opportunity",
)
REVIEW_FLAGS = (
    "responsive", "adds_value", "idiomatic", "factually_grounded",
    "context_understood", "non_generic", "non_repetitive", "recipient_expectation_ok",
)


class ReviewValidationError(ValueError):
    pass


def validate_review(payload: dict[str, Any], *, recipient_opted_in: bool,
                    x_ai_reply_approved: bool) -> dict[str, Any]:
    if payload.get("decision") not in DECISIONS or payload.get("final_decision") not in DECISIONS:
        raise ReviewValidationError("invalid review decision")
    scores = payload.get("scores")
    if not isinstance(scores, dict):
        raise ReviewValidationError("review scores are missing")
    for field in SCORE_FIELDS:
        value = scores.get(field)
        if type(value) is not int or not 0 <= value <= 5:
            raise ReviewValidationError(f"invalid score: {field}")
    review = payload.get("adversarial_review")
    if not isinstance(review, dict):
        raise ReviewValidationError("adversarial review is missing")
    if any(review.get(field) is not True for field in REVIEW_FLAGS):
        raise ReviewValidationError("adversarial review did not pass")
    if review.get("findings") not in ([], None):
        raise ReviewValidationError("adversarial review has unresolved findings")
    if not isinstance(payload.get("evidence"), list) or not payload["evidence"]:
        raise ReviewValidationError("source evidence is required")
    if not isinstance(payload.get("draft_en"), str):
        raise ReviewValidationError("English draft is missing")

    if payload["final_decision"] == "OPTED_IN_REPLY_CANDIDATE":
        if not recipient_opted_in or not x_ai_reply_approved:
            return {**payload, "final_decision": "DRAFT_ONLY"}
        if min(scores[field] for field in SCORE_FIELDS) < 4:
            return {**payload, "final_decision": "DRAFT_ONLY"}
    return payload


def review_candidate(candidate: Any, model_client: Any, *, recipient_opted_in: bool,
                     x_ai_reply_approved: bool, context: dict[str, Any] | None = None) -> dict[str, Any]:
    """Run the two-pass editorial prompt and enforce non-model authorization gates."""
    from pathlib import Path

    prompt_path = Path(__file__).resolve().parents[2] / "prompts" / "reply_research_contract.md"
    try:
        system_prompt = prompt_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ReviewValidationError("reply research prompt is unavailable") from exc

    source = {
        "post_id": candidate.post_id,
        "text": candidate.text,
        "url": candidate.permalink,
        "created_at": candidate.created_at.isoformat(),
        "author_id": candidate.author_id,
        "author_username": candidate.author_username,
        "author_followers": candidate.author_followers,
        "author_verified": candidate.author_verified,
        "public_metrics": {
            "likes": candidate.like_count,
            "reposts": candidate.repost_count,
            "replies": candidate.reply_count,
            "quotes": candidate.quote_count,
        },
        "context": context or {},
    }
    model_result = model_client.evaluate(system_prompt, source)
    return validate_review(
        model_result,
        recipient_opted_in=recipient_opted_in,
        x_ai_reply_approved=x_ai_reply_approved,
    )
