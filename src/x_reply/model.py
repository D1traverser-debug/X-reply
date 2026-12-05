"""OpenAI-compatible JSON model adapter; disabled unless configured."""

import json
from typing import Any

import httpx


class ModelError(RuntimeError):
    pass


class JsonModelClient:
    def __init__(self, api_key: str, model: str, base_url: str = "https://api.openai.com/v1",
                 timeout: float = 45.0):
        if not api_key or not model or not base_url:
            raise ValueError("LLM_API_KEY, LLM_MODEL and LLM_BASE_URL are required")
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def evaluate(self, system_prompt: str, user_payload: dict[str, Any]) -> dict[str, Any]:
        try:
            response = httpx.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}",
                         "Content-Type": "application/json"},
                json={
                    "model": self.model,
                    "temperature": 0.2,
                    "response_format": {"type": "json_object"},
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": json.dumps(user_payload, ensure_ascii=False)},
                    ],
                },
                timeout=self.timeout,
            )
        except httpx.HTTPError as exc:
            raise ModelError(f"Model request failed: {exc.__class__.__name__}") from exc
        if response.status_code >= 400:
            raise ModelError(f"Model request rejected: HTTP {response.status_code}")
        try:
            content = response.json()["choices"][0]["message"]["content"]
            result = json.loads(content)
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise ModelError("Model returned an invalid JSON review payload") from exc
        if not isinstance(result, dict):
            raise ModelError("Model review must be a JSON object")
        return result
