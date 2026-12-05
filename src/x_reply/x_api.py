"""X API v2 client for public discovery and authenticated account actions."""

from typing import Any

import httpx


class XApiError(RuntimeError):
    pass


class XApiClient:
    BASE_URL = "https://api.x.com/2"

    def __init__(self, bearer_token: str = "", user_access_token: str = "", timeout: float = 20.0):
        self.bearer_token = bearer_token
        self.user_access_token = user_access_token
        self.timeout = timeout

    def _get(self, path: str, *, user_context: bool, params: dict[str, Any] | None = None) -> dict[str, Any]:
        token = self.user_access_token if user_context else self.bearer_token
        label = "user access token" if user_context else "bearer token"
        if not token:
            raise XApiError(f"X {label} is not configured")
        try:
            response = httpx.get(
                f"{self.BASE_URL}{path}",
                params=params,
                headers={"Authorization": f"Bearer {token}"},
                timeout=self.timeout,
            )
        except httpx.HTTPError as exc:
            raise XApiError(f"X API request failed: {exc.__class__.__name__}") from exc
        if response.status_code >= 400:
            raise XApiError(f"X API GET {path} failed: HTTP {response.status_code}")
        try:
            payload = response.json()
        except ValueError as exc:
            raise XApiError(f"X API GET {path} returned invalid JSON") from exc
        if not isinstance(payload, dict):
            raise XApiError(f"X API GET {path} returned an invalid response shape")
        return payload

    def search_recent_payload(self, query: str, *, max_results: int = 100,
                               start_time: str | None = None) -> dict[str, Any]:
        if not query.strip():
            raise ValueError("X search query must not be empty")
        params = {
            "query": query,
            "max_results": max(10, min(max_results, 100)),
            "tweet.fields": "author_id,created_at,conversation_id,referenced_tweets,lang,public_metrics,entities,context_annotations,in_reply_to_user_id,possibly_sensitive",
            "expansions": "author_id",
            "user.fields": "username,name,verified,public_metrics,created_at,description",
            "sort_order": "recency",
        }
        if start_time:
            params["start_time"] = start_time
        payload = self._get("/tweets/search/recent", user_context=False, params=params)
        posts = payload.get("data")
        if isinstance(posts, list) and all(isinstance(post, dict) for post in posts):
            return payload
        meta = payload.get("meta")
        if posts is None and not payload.get("errors") and isinstance(meta, dict):
            if type(meta.get("result_count")) is int and meta["result_count"] == 0:
                return payload
        raise XApiError("X recent search returned no verifiable results payload")

    def search_recent(self, query: str, *, max_results: int = 100) -> list[dict[str, Any]]:
        payload = self.search_recent_payload(query, max_results=max_results)
        posts = payload.get("data")
        return posts if isinstance(posts, list) else []

    def get_authenticated_user(self) -> dict[str, Any]:
        payload = self._get("/users/me", user_context=True, params={"user.fields": "id,name,username"})
        user = payload.get("data")
        if not isinstance(user, dict):
            raise XApiError("X /users/me returned no user object")
        return user

    def create_reply(self, source_post_id: str, text: str) -> str:
        if not self.user_access_token:
            raise XApiError("X_ACCESS_TOKEN is not configured")
        if not source_post_id or not text.strip():
            raise ValueError("source_post_id and reply text are required")
        try:
            response = httpx.post(
                f"{self.BASE_URL}/tweets",
                headers={
                    "Authorization": f"Bearer {self.user_access_token}",
                    "Content-Type": "application/json",
                },
                json={"text": text, "reply": {"in_reply_to_tweet_id": source_post_id}},
                timeout=self.timeout,
            )
        except httpx.HTTPError as exc:
            raise XApiError(f"X reply request failed: {exc.__class__.__name__}") from exc
        if response.status_code >= 400:
            raise XApiError(f"X reply creation failed: HTTP {response.status_code}")
        try:
            reply_id = response.json().get("data", {}).get("id")
        except (ValueError, AttributeError) as exc:
            raise XApiError("X reply creation returned an invalid response") from exc
        if not reply_id:
            raise XApiError("X returned no reply ID; reconcile before retrying")
        return str(reply_id)
