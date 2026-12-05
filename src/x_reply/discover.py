"""Read-only discovery and transparent candidate pre-ranking."""

import os
from datetime import datetime, timezone

from .config import Settings
from .filtering import filter_candidates
from .ranking import rank_candidates
from .storage import JsonDiscoveryLedger
from .x_api import XApiClient


DEFAULT_SEARCH_QUERY = (
    '(AI OR "AI agents" OR "open source" OR developer OR startup OR robotics '
    'OR Solana OR crypto OR semiconductor OR design OR creator) '
    'lang:en -is:reply -is:retweet'
)


def resolve_search_query(value: str | None) -> str:
    return (value or DEFAULT_SEARCH_QUERY).strip()


def main() -> None:
    settings = Settings()
    query = resolve_search_query(os.environ.get("X_SEARCH_QUERY"))
    if not settings.can_search:
        raise SystemExit("X_BEARER_TOKEN is missing.")

    now = datetime.now(timezone.utc)
    start_time = (now - __import__("datetime").timedelta(minutes=settings.x_reply_freshness_minutes))
    api = XApiClient(settings.x_bearer_token)
    payload = api.search_recent_payload(
        query,
        max_results=settings.x_reply_max_candidates_per_run,
        start_time=start_time.isoformat(timespec="seconds").replace("+00:00", "Z"),
    )
    raw_posts = payload.get("data") or []
    includes = payload.get("includes") or {}
    users = {
        str(user.get("id")): user
        for user in includes.get("users", [])
        if isinstance(user, dict) and user.get("id") is not None
    }

    candidates = filter_candidates(
        raw_posts, now=now, freshness_minutes=settings.x_reply_freshness_minutes, users=users
    )
    ledger = JsonDiscoveryLedger(settings.x_reply_discovery_state_file)
    fresh = [post for post in candidates if not ledger.seen(post.post_id)]
    if fresh:
        for post in fresh:
            ledger.mark(post.post_id, now=now)
        ledger.save(now=now)

    ranked = rank_candidates(fresh)
    print(
        f"Fetched: {len(raw_posts)} | eligible originals: {len(candidates)} "
        f"| new candidates: {len(fresh)} | semantically reviewed: 0"
    )
    for post, score, reasons in ranked[:20]:
        author = f"@{post.author_username}" if post.author_username else post.author_id or "unknown"
        print(
            f"{score:05.2f}\t{author}\t{post.post_id}\t{post.created_at.isoformat()}\t"
            f"{','.join(reasons)}\t{post.permalink}\t{post.text[:240]}"
        )


if __name__ == "__main__":
    main()
