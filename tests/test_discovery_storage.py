from datetime import datetime, timedelta, timezone
import json

import pytest

from x_reply.storage import JsonDiscoveryLedger


NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)


def test_json_ledger_persists_and_deduplicates(tmp_path):
    path = tmp_path / "state.json"
    ledger = JsonDiscoveryLedger(str(path))
    assert not ledger.seen("123")
    ledger.mark("123", now=NOW)
    ledger.save(now=NOW)

    restored = JsonDiscoveryLedger(str(path))
    assert restored.seen("123")
    assert json.loads(path.read_text())["seen"]["123"] == NOW.isoformat()


def test_json_ledger_prunes_expired_ids(tmp_path):
    path = tmp_path / "state.json"
    ledger = JsonDiscoveryLedger(str(path), retention_days=7)
    ledger.mark("old", now=NOW - timedelta(days=8))
    ledger.mark("recent", now=NOW - timedelta(days=1))
    ledger.save(now=NOW)
    restored = JsonDiscoveryLedger(str(path))
    assert not restored.seen("old")
    assert restored.seen("recent")


def test_json_ledger_fails_closed_on_corrupt_state(tmp_path):
    path = tmp_path / "state.json"
    path.write_text("{not-json")
    with pytest.raises(RuntimeError):
        JsonDiscoveryLedger(str(path))
