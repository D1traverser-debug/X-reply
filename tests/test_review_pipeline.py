from datetime import datetime, timezone

from x_reply.filtering import filter_candidates
from x_reply.review import review_candidate


def test_review_candidate_uses_source_payload_and_enforces_opt_in_gate(tmp_path, monkeypatch):
    post = {
        "id": "123",
        "text": "A concrete original post worth discussing.",
        "created_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "author_id": "a1",
        "conversation_id": "123",
    }
    candidate = filter_candidates([post], now=datetime.now(timezone.utc))[0]
    monkeypatch.chdir(tmp_path)
    prompt_dir = tmp_path / "prompts"
    prompt_dir.mkdir()
    (prompt_dir / "reply_research_contract.md").write_text("test system prompt")

    class FakeModel:
        def evaluate(self, system_prompt, payload):
            assert system_prompt == "test system prompt"
            assert payload["post_id"] == "123"
            return {
                "decision": "OPTED_IN_REPLY_CANDIDATE",
                "final_decision": "OPTED_IN_REPLY_CANDIDATE",
                "scores": {
                    "substance": 5, "originality_information_gain": 5,
                    "conversation_value": 5, "topical_fit": 5,
                    "source_reliability": 5, "reply_opportunity": 5,
                },
                "evidence": [{"claim_or_observation": "source text", "source_url": "https://x.com/123", "kind": "fact"}],
                "draft_en": "A specific contribution.",
                "adversarial_review": {
                    "responsive": True, "adds_value": True, "idiomatic": True,
                    "factually_grounded": True, "context_understood": True,
                    "non_generic": True, "non_repetitive": True,
                    "recipient_expectation_ok": True, "findings": [],
                },
            }

    result = review_candidate(
        candidate, FakeModel(), recipient_opted_in=False, x_ai_reply_approved=False
    )
    assert result["final_decision"] == "DRAFT_ONLY"
