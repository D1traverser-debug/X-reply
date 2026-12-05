import pytest

from x_reply.x_api import XApiClient, XApiError


def test_valid_empty_search_is_not_a_missing_payload(monkeypatch):
    client = XApiClient("fake")
    monkeypatch.setattr(client, "_get", lambda *args, **kwargs: {"meta": {"result_count": 0}})
    assert not client.search_recent("from:XDevelopers")
    monkeypatch.setattr(client, "_get", lambda *args, **kwargs: {"errors": [{"title": "failure"}]})
    with pytest.raises(XApiError):
        client.search_recent("from:XDevelopers")
