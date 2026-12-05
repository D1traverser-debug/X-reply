import pytest

from x_reply.model import JsonModelClient


def test_model_client_requires_provider_configuration():
    with pytest.raises(ValueError):
        JsonModelClient("", "model")


def test_model_client_parses_json_response(monkeypatch):
    client = JsonModelClient("secret", "test-model")

    class Response:
        status_code = 200

        def json(self):
            return {"choices": [{"message": {"content": '{"decision":"SKIP"}'}}]}

    monkeypatch.setattr("x_reply.model.httpx.post", lambda *args, **kwargs: Response())
    assert client.evaluate("system", {"post": "text"}) == {"decision": "SKIP"}
