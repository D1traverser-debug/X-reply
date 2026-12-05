"""Independent read-only account and search probes. Never refresh or publish."""

import os
import re

from .config import Settings
from .x_api import XApiClient, XApiError


def probe(settings: Settings, expected_username: str) -> tuple[str, str]:
    """Return sanitized outcomes even when one probe fails."""
    api = XApiClient(
        bearer_token=settings.x_bearer_token,
        user_access_token=settings.x_access_token,
    )

    account = "ACCOUNT_CREDENTIAL_MISSING"
    if settings.x_access_token:
        try:
            me = api.get_authenticated_user()
            username = me.get("username")
            if not me.get("id") or not isinstance(username, str) or not username:
                account = "ACCOUNT_RESPONSE_INCOMPLETE"
            elif username.casefold() != expected_username.casefold():
                account = "ACCOUNT_MISMATCH"
            else:
                account = "ACCOUNT_IDENTITY_OK"
        except (XApiError, ValueError, TypeError, AttributeError) as exc:
            account = _failure("ACCOUNT", exc)

    search = "SEARCH_CREDENTIAL_MISSING"
    if settings.x_bearer_token:
        try:
            api.search_recent("from:XDevelopers -is:reply -is:retweet", max_results=10)
            search = "SEARCH_READ_OK"
        except (XApiError, ValueError, TypeError, AttributeError) as exc:
            search = _failure("SEARCH", exc)

    return account, search


def _failure(label: str, error: Exception) -> str:
    match = re.search(r"HTTP ([1-5][0-9]{2})$", str(error)) if isinstance(error, XApiError) else None
    return f"{label}_HTTP_{match.group(1)}" if match else f"{label}_PROBE_FAILED"


def main() -> None:
    expected = os.environ.get("X_EXPECTED_USERNAME", "").strip().removeprefix("@")
    if not re.fullmatch(r"[A-Za-z0-9_]{1,15}", expected):
        raise SystemExit("X_EXPECTED_USERNAME must identify the expected X account.")
    account, search = probe(Settings(), expected)
    print(f"{account} {search}")
    if (account, search) != ("ACCOUNT_IDENTITY_OK", "SEARCH_READ_OK"):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
