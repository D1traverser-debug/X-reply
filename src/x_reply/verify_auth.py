"""Read-only live authentication check; never publishes."""

from .config import Settings
from .x_api import XApiClient, XApiError


def main() -> None:
    settings = Settings()
    if not settings.x_access_token:
        raise SystemExit("X_ACCESS_TOKEN secret is missing")
    if not settings.x_bearer_token:
        raise SystemExit("X_BEARER_TOKEN secret is missing")

    api = XApiClient(
        bearer_token=settings.x_bearer_token,
        user_access_token=settings.x_access_token,
    )
    try:
        me = api.get_authenticated_user()
        if not me.get("id") or not me.get("username"):
            raise XApiError("X /users/me returned incomplete account identity")
        print(f"USER_CONTEXT_OK username=@{me['username']} user_id={me['id']}")

        posts = api.search_recent("from:XDevelopers -is:reply -is:retweet", max_results=10)
        print(f"APP_SEARCH_OK results={len(posts)}")
    except XApiError as exc:
        raise SystemExit(f"AUTH_CHECK_FAILED: {exc}") from exc


if __name__ == "__main__":
    main()
