from x_reply.config import Settings
from x_reply.verify_auth import probe
from x_reply.x_api import XApiClient, XApiError


def test_success_and_case_insensitive_identity(monkeypatch):
    monkeypatch.setattr(XApiClient, "get_authenticated_user",
                        lambda self: {"id": "123", "username": "example"})
    monkeypatch.setattr(XApiClient, "search_recent", lambda *args, **kwargs: [])
    assert probe(Settings(x_access_token="user", x_bearer_token="app"), "EXAMPLE") == (
        "ACCOUNT_IDENTITY_OK", "SEARCH_READ_OK"
    )
    assert probe(Settings(x_access_token="user", x_bearer_token="app"), "wrong") == (
        "ACCOUNT_MISMATCH", "SEARCH_READ_OK"
    )


def test_search_still_runs_when_account_fails(monkeypatch):
    def rejected(self):
        raise XApiError("X API GET /users/me failed: HTTP 401")
    monkeypatch.setattr(XApiClient, "get_authenticated_user", rejected)
    monkeypatch.setattr(XApiClient, "search_recent", lambda *args, **kwargs: [])
    assert probe(Settings(x_access_token="user", x_bearer_token="app"), "target") == (
        "ACCOUNT_HTTP_401", "SEARCH_READ_OK"
    )
