"""Read-only discovery command. It never publishes."""

from datetime import datetime, timezone

from .config import Settings
from .filtering import filter_candidates
from .x_api import XApiClient


def main() -> None:
    settings = Settings()
    query = __import__("os").environ.get("X_SEARCH_QUERY", "").strip()
    if not query:
        raise SystemExit("X_SEARCH_QUERY is empty; configure the intended topics before discovery.")
    if not settings.can_search:
        raise SystemExit("X_BEARER_TOKEN is missing.")
    api = XApiClient(settings.x_bearer_token)
    raw_posts = api.search_recent(query, max_results=settings.x_reply_max_candidates_per_run)
    now = datetime.now(timezone.utc)
    candidates = filter_candidates(
        raw_posts, now=now, freshness_minutes=settings.x_reply_freshness_minutes
    )
    print(f"Fetched: {len(raw_posts)} | eligible originals: {len(candidates)}")
    for post in candidates:
        print(f"{post.post_id}\t{post.created_at.isoformat()}\t{post.permalink}\t{post.text[:240]}")


if __name__ == "__main__":
    main()
