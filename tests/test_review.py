import pytest

from x_reply.review import ReviewValidationError, validate_review


def valid_payload():
    return {
        "decision": "OPTED_IN_REPLY_CANDIDATE",
        "final_decision": "OPTED_IN_REPLY_CANDIDATE",
        "scores": {
            "substance": 5,
            "originality_information_gain": 4,
            "conversation_value": 4,
            "topical_fit": 4,
            "source_reliability": 5,
            "reply_opportunity": 4,
        },
        "evidence": [{"claim_or_observation": "directly stated", "source_url": "https://x.com", "kind": "fact"}],
        "draft_en": "A useful, concise contribution.",
        "adversarial_review": {
            "responsive": True,
            "adds_value": True,
            "idiomatic": True,
            "factually_grounded": True,
            "context_understood": True,
            "non_generic": True,
            "non_repetitive": True,
            "recipient_expectation_ok": True,
            "findings": [],
        },
    }


def test_unapproved_or_non_opted_in_reply_is_downgraded_to_draft():
    result = validate_review(valid_payload(), recipient_opted_in=False, x_ai_reply_approved=False)
    assert result["final_decision"] == "DRAFT_ONLY"


def test_opted_in_and_approved_high_quality_candidate_can_pass_gate():
    result = validate_review(valid_payload(), recipient_opted_in=True, x_ai_reply_approved=True)
    assert result["final_decision"] == "OPTED_IN_REPLY_CANDIDATE"


def test_critical_review_failure_rejects_candidate():
    payload = valid_payload()
    payload["adversarial_review"]["factually_grounded"] = False
    with pytest.raises(ReviewValidationError):
        validate_review(payload, recipient_opted_in=True, x_ai_reply_approved=True)


def test_missing_evidence_fails_closed():
    payload = valid_payload()
    payload["evidence"] = []
    with pytest.raises(ReviewValidationError):
        validate_review(payload, recipient_opted_in=True, x_ai_reply_approved=True)
