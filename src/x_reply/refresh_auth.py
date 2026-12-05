"""Refresh the X user token and persist only the encrypted rotated refresh token."""

import os
from pathlib import Path

from .config import Settings
from .oauth import XOAuthClient
from .token_state import RefreshTokenState


def main() -> None:
    settings = Settings()
    if not (settings.x_client_id and settings.x_client_secret):
        raise SystemExit("X OAuth client credentials are missing.")
    state = RefreshTokenState(settings.x_reply_oauth_state_file, settings.x_client_secret)
    current_refresh = state.load(settings.x_refresh_token)
    tokens = XOAuthClient(settings.x_client_id, settings.x_client_secret).refresh(current_refresh)

    # Persist the replacement before any subsequent X action. Never print either token.
    state.save(tokens.refresh_token or current_refresh)
    github_env = os.environ.get("GITHUB_ENV")
    if not github_env:
        raise SystemExit("GITHUB_ENV is required; refusing to expose the access token on stdout.")
    with Path(github_env).open("a", encoding="utf-8") as stream:
        stream.write(f"X_ACCESS_TOKEN={tokens.access_token}\n")
    print(f"OAUTH_REFRESH_OK expires_in={tokens.expires_in} refresh_rotated={bool(tokens.refresh_token)}")


if __name__ == "__main__":
    main()
