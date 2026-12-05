"""Transparent pre-ranking signals; not semantic quality approval."""

from math import log1p
from .models import CandidatePost


def screening_score(post: CandidatePost) -> tuple[float, list[str]]:
    text = " ".join(post.text.split())
    score = 0.0
    reasons: list[str] = []

    if 50 <= len(text) <= 900:
        score += 18
        reasons.append("substantive_length")
    elif 25 <= len(text) < 50 or 900 < len(text) <= 1800:
        score += 8
        reasons.append("readable_length")

    engagement = post.like_count + 2 * post.repost_count + post.quote_count + 0.25 * post.reply_count
    if engagement:
        score += min(28.0, log1p(engagement) * 4.0)
        reasons.append("observed_engagement")

    if post.author_followers:
        score += min(12.0, log1p(post.author_followers) * 1.2)
        reasons.append("author_reach_signal")
    if post.author_verified:
        score += 3
        reasons.append("verified_account_signal")
    if any(ch.isdigit() for ch in text):
        score += 5
        reasons.append("specific_detail_signal")
    if "?" in text:
        score += 3
        reasons.append("discussion_signal")
    if len(set(text.lower().split())) >= 12:
        score += 6
        reasons.append("lexical_variety_signal")

    return min(100.0, round(score, 2)), reasons


def rank_candidates(posts: list[CandidatePost]) -> list[tuple[CandidatePost, float, list[str]]]:
    ranked = [(post, *screening_score(post)) for post in posts]
    return sorted(ranked, key=lambda item: (item[1], item[0].created_at), reverse=True)
