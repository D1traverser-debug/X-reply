"""Deterministic filtering for original X posts."""

from datetime import datetime, timedelta, timezone
from typing import Any

from .models import CandidatePost


def is_original_post(raw: dict[str, Any]) -> bool:
    """Accept only standalone posts; reject reply, quote and repost relations."""
    refs = raw.get("referenced_tweets", raw.get("referenced_posts", []))
    if not isinstance(refs, list) or refs:
        return False
    if raw.get("in_reply_to_user_id"):
        return False
    conversation_id = raw.get("conversation_id")
    post_id = raw.get("id")
    return bool(post_id and conversation_id == post_id and raw.get("author_id"))


def parse_candidate(raw: dict[str, Any], users: dict[str, dict[str, Any]] | None = None) -> CandidatePost:
    created = datetime.fromisoformat(raw["created_at"].replace("Z", "+00:00"))
    post_id = str(raw["id"])
    author_id = str(raw.get("author_id") or "")
    author = (users or {}).get(author_id, {})
    author_metrics = author.get("public_metrics") or {}
    post_metrics = raw.get("public_metrics") or {}
    return CandidatePost(
        post_id=post_id,
        text=raw["text"],
        author_id=author_id or None,
        created_at=created,
        conversation_id=raw.get("conversation_id"),
        permalink=f"https://x.com/i/web/status/{post_id}",
        author_username=author.get("username"),
        author_followers=max(0, int(author_metrics.get("followers_count", 0) or 0)),
        author_verified=bool(author.get("verified", False)),
        like_count=max(0, int(post_metrics.get("like_count", 0) or 0)),
        repost_count=max(0, int(post_metrics.get("repost_count", post_metrics.get("retweet_count", 0)) or 0)),
        reply_count=max(0, int(post_metrics.get("reply_count", 0) or 0)),
        quote_count=max(0, int(post_metrics.get("quote_count", 0) or 0)),
    )


def within_freshness_window(
    post: CandidatePost, *, now: datetime, freshness_minutes: int = 10
) -> bool:
    if now.tzinfo is None or post.created_at.tzinfo is None:
        raise ValueError("timestamps must be timezone-aware")
    age = now.astimezone(timezone.utc) - post.created_at.astimezone(timezone.utc)
    return timedelta(0) <= age <= timedelta(minutes=freshness_minutes)


def filter_candidates(
    posts: list[dict[str, Any]], *, now: datetime, freshness_minutes: int = 10,
    users: dict[str, dict[str, Any]] | None = None,
) -> list[CandidatePost]:
    result = []
    for raw in posts:
        if not isinstance(raw, dict) or not is_original_post(raw):
            continue
        try:
            candidate = parse_candidate(raw, users)
        except (AttributeError, KeyError, TypeError, ValueError):
            continue
        if candidate.created_at.utcoffset() is None:
            continue
        if within_freshness_window(candidate, now=now, freshness_minutes=freshness_minutes):
            result.append(candidate)
    return result
