"""CLI entrypoint for local diagnostics."""

from .config import Settings


def main() -> None:
    settings = Settings()
    print("X Reply configuration loaded.")
    print(f"Search credentials configured: {settings.can_search}")
    print(f"Publishing enabled and credentialed: {settings.can_publish}")
    print(f"Freshness window: {settings.x_reply_freshness_minutes} minutes")
    print(f"Schedule target: {settings.x_reply_schedule_minutes} minutes")


if __name__ == "__main__":
    main()
