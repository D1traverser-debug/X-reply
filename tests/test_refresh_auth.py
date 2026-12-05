from datetime import datetime
from pathlib import Path

from x_reply import refresh_auth
from x_reply.config import Settings
from x_reply.oauth import OAuthTokens


def test_refresh_command_saves_rotated_token_and_exports_access_token(tmp_path, monkeypatch, capsys):
    env_file = tmp_path / "github_env"
    state_file = tmp_path / "oauth_state.enc"
    monkeypatch.setenv("GITHUB_ENV", str(env_file))
    settings = Settings(
        x_client_id="client-id",
        x_client_secret="client-secret",
        x_refresh_token="bootstrap-refresh",
        x_reply_oauth_state_file=str(state_file),
    )
    monkeypatch.setattr(refresh_auth, "Settings", lambda: settings)

    class FakeState:
        def __init__(self, path, secret):
            assert path == str(state_file)
            assert secret == "client-secret"

        def load(self, bootstrap):
            assert bootstrap == "bootstrap-refresh"
            return "latest-refresh"

        def save(self, token):
            assert token == "rotated-refresh"

    class FakeOAuth:
        def __init__(self, client_id, client_secret):
            assert client_id == "client-id"
            assert client_secret == "client-secret"

        def refresh(self, token):
            assert token == "latest-refresh"
            return OAuthTokens("short-lived-access", "rotated-refresh", 7200, "bearer")

    monkeypatch.setattr(refresh_auth, "RefreshTokenState", FakeState)
    monkeypatch.setattr(refresh_auth, "XOAuthClient", FakeOAuth)
    refresh_auth.main()
    assert env_file.read_text() == "X_ACCESS_TOKEN=short-lived-access\n"
    assert "short-lived-access" not in capsys.readouterr().out
