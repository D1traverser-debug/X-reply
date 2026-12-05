"""Authenticated encryption for rotated OAuth refresh tokens stored in public Git."""

import base64
import hashlib
import hmac
import json
import os
import tempfile
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


_AAD = b"x-reply-oauth-refresh-state:v1"
_KEY_CONTEXT = b"x-reply-oauth-refresh-key:v1"


class TokenStateError(RuntimeError):
    pass


def _key(client_secret: str) -> bytes:
    if not client_secret:
        raise ValueError("X_CLIENT_SECRET is required to protect token state")
    return hmac.new(client_secret.encode("utf-8"), _KEY_CONTEXT, hashlib.sha256).digest()


def encrypt_refresh_token(refresh_token: str, client_secret: str) -> str:
    if not refresh_token:
        raise ValueError("refresh token is required")
    nonce = os.urandom(12)
    ciphertext = AESGCM(_key(client_secret)).encrypt(nonce, refresh_token.encode("utf-8"), _AAD)
    return json.dumps({
        "version": 1,
        "nonce": base64.b64encode(nonce).decode("ascii"),
        "ciphertext": base64.b64encode(ciphertext).decode("ascii"),
    }, sort_keys=True, separators=(",", ":")) + "\n"


def decrypt_refresh_token(serialized: str, client_secret: str) -> str:
    try:
        payload = json.loads(serialized)
        if payload.get("version") != 1:
            raise TokenStateError("unsupported encrypted token state version")
        nonce = base64.b64decode(payload["nonce"], validate=True)
        ciphertext = base64.b64decode(payload["ciphertext"], validate=True)
        if len(nonce) != 12:
            raise TokenStateError("invalid encrypted token state nonce")
        clear = AESGCM(_key(client_secret)).decrypt(nonce, ciphertext, _AAD)
        token = clear.decode("utf-8")
        if not token:
            raise TokenStateError("decrypted refresh token is empty")
        return token
    except TokenStateError:
        raise
    except Exception as exc:
        raise TokenStateError("encrypted refresh token state cannot be decrypted") from exc


class RefreshTokenState:
    def __init__(self, path: str, client_secret: str):
        self.path = Path(path)
        self.client_secret = client_secret

    def load(self, bootstrap_refresh_token: str = "") -> str:
        if self.path.exists():
            return decrypt_refresh_token(self.path.read_text(encoding="utf-8"), self.client_secret)
        if not bootstrap_refresh_token:
            raise TokenStateError("no encrypted refresh state or bootstrap X_REFRESH_TOKEN is available")
        return bootstrap_refresh_token

    def save(self, refresh_token: str) -> None:
        serialized = encrypt_refresh_token(refresh_token, self.client_secret)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, temporary = tempfile.mkstemp(dir=str(self.path.parent), prefix=".oauth-state-")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                stream.write(serialized)
            os.replace(temporary, self.path)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)
