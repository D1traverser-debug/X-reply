"""Minimal X API v2 client for recent search and gated reply creation."""

from typing import Any

import httpx


class XApiError(RuntimeError):
    pass


class XApiClient:
    BASE_URL = "https://api.x.com/2"

    def __init__(self, bearer_token: str, user_access_token: str = "", timeout: float = 20.0):
        self.bearer_token = bearer_token
        self.user_access_token = user_access_token
        self.timeout = timeout

    def search_recent(self, query: str, *, max_results: int = 100) -> list[dict[str, Any]]:
        if not self.bearer_token:
            raise XApiError("X_BEARER_TOKEN is not configured")
        params = {
            "query": query,
            "max_results": max(10, min(max_results, 100)),
            "tweet.fields": "author_id,created_at,conversation_id,referenced_tweets,lang",
            "expansions": "author_id",
            "user.fields": "username,name",
        }
        headers = {"Authorization": f"Bearer {self.bearer_token}"}
        with httpx.Client(timeout=self.timeout) as client:
            response = client.get(f"{self.BASE_URL}/tweets/search/recent", params=params, headers=headers)
        if response.status_code >= 400:
            raise XApiError(f"X recent search failed: HTTP {response.status_code}: {response.text[:500]}")
        payload = response.json()
        return payload.get("data", [])

    def create_reply(self, source_post_id: str, text: str) -> str:
        if not self.user_access_token:
            raise XApiError("X_USER_ACCESS_TOKEN is not configured")
        headers = {
            "Authorization": f"Bearer {self.user_access_token}",
            "Content-Type": "application/json",
        }
        body = {"text": text, "reply": {"in_reply_to_tweet_id": source_post_id}}
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(f"{self.BASE_URL}/tweets", headers=headers, json=body)
        if response.status_code >= 400:
            raise XApiError(f"X reply creation failed: HTTP {response.status_code}: {response.text[:500]}")
        data = response.json().get("data", {})
        reply_id = data.get("id")
        if not reply_id:
            raise XApiError("X accepted the request but returned no reply ID; reconcile before retrying")
        return str(reply_id)
