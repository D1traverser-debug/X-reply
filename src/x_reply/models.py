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
    author_username: str | None = None
    author_followers: int = 0
    author_verified: bool = False
    like_count: int = 0
    repost_count: int = 0
    reply_count: int = 0
    quote_count: int = 0


@dataclass(frozen=True)
class DraftReply:
    source_post_id: str
    text_en: str
    explanation_zh: str
    rationale: str = ""
