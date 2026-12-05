from datetime import datetime, timezone

import pytest

from x_reply.filtering import filter_candidates
from x_reply.ranking import rank_candidates, screening_score


NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)


def raw(post_id, likes=0, reposts=0, replies=0, text="A useful original post with concrete details 2026?"):
    return {
        "id": post_id,
        "text": text,
        "created_at": NOW.isoformat().replace("+00:00", "Z"),
        "author_id": "author-1",
        "conversation_id": post_id,
        "public_metrics": {
            "like_count": likes,
            "retweet_count": reposts,
            "reply_count": replies,
            "quote_count": 0,
        },
    }


def test_filter_attaches_author_and_engagement_metadata():
    post = raw("1", likes=30, reposts=4, replies=5)
    users = {"author-1": {"username": "builder", "verified": True,
             "public_metrics": {"followers_count": 12000}}}
    candidates = filter_candidates([post], now=NOW, users=users)
    assert candidates[0].author_username == "builder"
    assert candidates[0].author_followers == 12000
    assert candidates[0].like_count == 30
    assert candidates[0].author_verified is True


def test_ranker_is_transparent_and_deterministic():
    low = filter_candidates([raw("low")], now=NOW)[0]
    high = filter_candidates([raw("high", likes=500, reposts=60)], now=NOW)[0]
    ranked = rank_candidates([low, high])
    assert ranked[0][0].post_id == "high"
    assert "observed_engagement" in ranked[0][2]
    assert ranked[0][1] > ranked[1][1]


def test_pre_ranker_caps_score_and_reports_only_observed_signals():
    post = filter_candidates([raw("x", likes=1000000, reposts=100000)], now=NOW)[0]
    score, reasons = screening_score(post)
    assert 0 <= score <= 100
    assert "observed_engagement" in reasons
    assert "excellent" not in " ".join(reasons)
