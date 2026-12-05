import pytest

from x_reply.x_api import XApiClient, XApiError


def test_valid_empty_search_is_not_a_missing_payload(monkeypatch):
    client = XApiClient("fake")
    monkeypatch.setattr(client, "_get", lambda *args, **kwargs: {"meta": {"result_count": 0}})
    assert not client.search_recent("from:XDevelopers")
    monkeypatch.setattr(client, "_get", lambda *args, **kwargs: {"errors": [{"title": "failure"}]})
    with pytest.raises(XApiError):
        client.search_recent("from:XDevelopers")


def test_recent_search_requests_recency_and_author_context(monkeypatch):
    client = XApiClient("fake")
    captured = {}

    def fake_get(path, *, user_context, params=None):
        captured.update(params or {})
        return {"data": [], "meta": {"result_count": 0}}

    monkeypatch.setattr(client, "_get", fake_get)
    assert client.search_recent_payload("python", start_time="2026-12-06T00:00:00Z")["meta"]["result_count"] == 0
    assert captured["sort_order"] == "recency"
    assert captured["start_time"] == "2026-12-06T00:00:00Z"
    assert "context_annotations" in captured["tweet.fields"]
    assert "public_metrics" in captured["user.fields"]
