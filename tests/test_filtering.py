from datetime import datetime, timedelta, timezone

from x_reply.filtering import filter_candidates, is_original_post


NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)


def raw(post_id: str, created_at: datetime, **extra):
    return {
        "id": post_id,
        "text": "A useful original post",
        "created_at": created_at.isoformat().replace("+00:00", "Z"),
        "author_id": "123",
        "conversation_id": post_id,
        **extra,
    }


def test_accepts_standalone_post():
    assert is_original_post(raw("1", NOW))


def test_rejects_reply_by_conversation_id():
    post = raw("2", NOW, conversation_id="parent")
    assert not is_original_post(post)


def test_rejects_quote_or_repost_reference():
    post = raw("3", NOW, referenced_tweets=[{"type": "quoted", "id": "parent"}])
    assert not is_original_post(post)


def test_freshness_window_is_inclusive_at_ten_minutes():
    posts = [
        raw("fresh", NOW - timedelta(minutes=10)),
        raw("stale", NOW - timedelta(minutes=10, seconds=1)),
        raw("future", NOW + timedelta(seconds=1)),
    ]
    result = filter_candidates(posts, now=NOW, freshness_minutes=10)
    assert [item.post_id for item in result] == ["fresh"]
