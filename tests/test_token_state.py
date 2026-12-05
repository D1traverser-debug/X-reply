import json

import pytest

from x_reply.token_state import (
    RefreshTokenState,
    TokenStateError,
    decrypt_refresh_token,
    encrypt_refresh_token,
)


def test_refresh_token_encryption_round_trip():
    encrypted = encrypt_refresh_token("refresh-secret", "client-secret")
    assert "refresh-secret" not in encrypted
    assert decrypt_refresh_token(encrypted, "client-secret") == "refresh-secret"


def test_wrong_client_secret_cannot_decrypt():
    encrypted = encrypt_refresh_token("refresh-secret", "client-secret")
    with pytest.raises(TokenStateError):
        decrypt_refresh_token(encrypted, "wrong-secret")


def test_state_bootstraps_then_prefers_encrypted_rotated_value(tmp_path):
    path = tmp_path / "oauth_state.enc"
    store = RefreshTokenState(str(path), "client-secret")
    assert store.load("initial-refresh") == "initial-refresh"
    store.save("rotated-refresh")
    assert store.load("stale-bootstrap-token") == "rotated-refresh"


def test_corrupt_state_fails_closed(tmp_path):
    path = tmp_path / "oauth_state.enc"
    path.write_text(json.dumps({"version": 99}))
    store = RefreshTokenState(str(path), "client-secret")
    with pytest.raises(TokenStateError):
        store.load("bootstrap-token")
