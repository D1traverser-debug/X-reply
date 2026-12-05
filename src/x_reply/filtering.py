"""Deterministic filtering for original X posts."""

from datetime import datetime, timedelta, timezone
from typing import Any

from .models import CandidatePost


def is_original_post(raw: dict[str, Any]) -> bool:
    """Accept only standalone posts; reject reply, quote and repost relations."""
    refs = raw.get("referenced_tweets", [])
    if not isinstance(refs, list) or refs:
        return False
    conversation_id = raw.get("conversation_id")
    post_id = raw.get("id")
    return bool(post_id and conversation_id == post_id and raw.get("author_id"))


def parse_candidate(raw: dict[str, Any]) -> CandidatePost:
    created = datetime.fromisoformat(raw["created_at"].replace("Z", "+00:00"))
    post_id = str(raw["id"])
    return CandidatePost(
        post_id=post_id,
        text=raw["text"],
        author_id=raw.get("author_id"),
        created_at=created,
        conversation_id=raw.get("conversation_id"),
        permalink=f"https://x.com/i/web/status/{post_id}",
    )


def within_freshness_window(
    post: CandidatePost, *, now: datetime, freshness_minutes: int = 10
) -> bool:
    if now.tzinfo is None or post.created_at.tzinfo is None:
        raise ValueError("timestamps must be timezone-aware")
    age = now.astimezone(timezone.utc) - post.created_at.astimezone(timezone.utc)
    return timedelta(0) <= age <= timedelta(minutes=freshness_minutes)


def filter_candidates(
    posts: list[dict[str, Any]], *, now: datetime, freshness_minutes: int = 10
) -> list[CandidatePost]:
    result = []
    for raw in posts:
        if not is_original_post(raw):
            continue
        try:
            candidate = parse_candidate(raw)
        except (AttributeError, KeyError, TypeError, ValueError):
            continue
        if candidate.created_at.utcoffset() is None:
            continue
        if within_freshness_window(candidate, now=now, freshness_minutes=freshness_minutes):
            result.append(candidate)
    return result
