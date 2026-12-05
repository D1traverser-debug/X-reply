from x_reply.storage import ReplyLedger


def test_ledger_deduplicates_post_ids(tmp_path):
    ledger = ReplyLedger(str(tmp_path / "ledger.sqlite3"))
    assert not ledger.seen("123")
    ledger.mark("123", "drafted")
    assert ledger.seen("123")
    ledger.mark("123", "published", "reply-456")
    assert ledger.seen("123")
