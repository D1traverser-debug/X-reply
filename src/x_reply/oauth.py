"""OAuth 2.0 refresh-token exchange for X API.

The caller must securely persist any rotated refresh_token returned by X.
Never log token values.
"""

from dataclasses import dataclass

import httpx


class OAuthError(RuntimeError):
    """Raised when the X OAuth token endpoint rejects or cannot complete a grant."""


@dataclass(frozen=True)
class OAuthTokens:
    access_token: str
    refresh_token: str | None
    expires_in: int
    token_type: str


class XOAuthClient:
    TOKEN_URL = "https://api.x.com/2/oauth2/token"

    def __init__(self, client_id: str, client_secret: str, timeout: float = 20.0):
        if not client_id or not client_secret:
            raise ValueError("X OAuth client credentials are required")
        self.client_id = client_id
        self.client_secret = client_secret
        self.timeout = timeout

    def refresh(self, refresh_token: str) -> OAuthTokens:
        if not refresh_token:
            raise ValueError("X_REFRESH_TOKEN is required")
        try:
            response = httpx.post(
                self.TOKEN_URL,
                data={"grant_type": "refresh_token", "refresh_token": refresh_token},
                auth=(self.client_id, self.client_secret),
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                timeout=self.timeout,
            )
        except httpx.HTTPError as exc:
            raise OAuthError(f"X OAuth refresh request failed: {exc.__class__.__name__}") from exc
        if response.status_code >= 400:
            # Do not include response body: providers may echo sensitive request details.
            raise OAuthError(f"X OAuth refresh rejected: HTTP {response.status_code}")
        try:
            payload = response.json()
            access_token = payload["access_token"]
            expires_in = int(payload["expires_in"])
            token_type = payload.get("token_type", "bearer")
        except (ValueError, KeyError, TypeError) as exc:
            raise OAuthError("X OAuth response was missing required token fields") from exc
        rotated_refresh = payload.get("refresh_token")
        if not isinstance(access_token, str) or not access_token or expires_in <= 0:
            raise OAuthError("X OAuth response contained invalid token metadata")
        if rotated_refresh is not None and (not isinstance(rotated_refresh, str) or not rotated_refresh):
            raise OAuthError("X OAuth response contained an invalid rotated refresh token")
        return OAuthTokens(
            access_token=access_token,
            refresh_token=rotated_refresh,
            expires_in=expires_in,
            token_type=str(token_type),
        )
