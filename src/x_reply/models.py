"""Domain models for discovered X posts and drafted replies."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class CandidatePost:
    post_id: str
    text: str
    author_id: str | None
    created_at: datetime
    conversation_id: str | None = None
    permalink: str | None = None


@dataclass(frozen=True)
class DraftReply:
    source_post_id: str
    text_en: str
    explanation_zh: str
    rationale: str = ""
