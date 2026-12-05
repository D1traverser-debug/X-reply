# X Reply

An owner-controlled X discovery, filtering, research, reply-drafting and publishing system.

## Current status

This repository contains a verified read-only X account/search integration, scheduled-discovery code, candidate pre-ranking, persistent public-ID deduplication, and a configurable semantic-review adapter. Scheduled execution on main, model-provider execution and publishing are not yet enabled or accepted. Publishing is disabled by default.

## Operating contract

- Search recent original posts on a configurable schedule.
- Keep the discovery window bounded to the requested 10-minute freshness window; use a separate overlap/recovery mechanism to avoid scheduler gaps.
- Exclude replies, quotes and reposts using structured X API fields, not text heuristics.
- Deduplicate by source post ID before drafting and again before publishing.
- Produce source-grounded English replies with a Chinese explanation for owner review.
- Never publish when the source is ambiguous, the reply fails quality checks, credentials are missing, or publishing is disabled.
- Apply conservative rate limits and persist an auditable outcome for every candidate.
- Do not store credentials, access tokens, private account data or raw private conversation in this public repository.

## Security

Use GitHub Actions Secrets or a local environment file excluded by .gitignore. Never commit secrets. Rotate any credential accidentally exposed in a public commit.

## Development

```bash
python -m pip install -e ".[dev]"
pytest
```

## Configuration

Copy .env.example to .env locally and configure the required X API credentials. Do not commit .env.

## Current milestone

M1 integration branch: account identity and recent-search access passed a read-only live GitHub Actions run. The discovery path now uses relevance-ranked search, strict original-post/freshness filters, author/post metadata, transparent pre-ranking and persistent seven-day deduplication. Semantic review has a provider-neutral adapter, fail-closed validator and SMS-derived quality contract, but no LLM provider is configured or wired into the scheduled job. Publishing remains disabled.

## OAuth 2.0 refresh-token handling

The X OAuth client is implemented in `src/x_reply/oauth.py`. It exchanges
`X_REFRESH_TOKEN` for a short-lived access token using the configured
`X_CLIENT_ID` and `X_CLIENT_SECRET`. If X returns a replacement refresh
token, the client returns it to the caller.

**Important deployment blocker:** GitHub Actions repository secrets are
read-only to the workflow's default token. A scheduled workflow cannot safely
overwrite `X_REFRESH_TOKEN` itself. Because X may rotate refresh tokens, do
not enable unattended publishing until a secure writable secret store is
connected and refresh-token rotation has been tested end to end. Do not put
tokens in a public repository, logs, artifacts or caches.

The current workflow remains discovery-only and publishing remains disabled.
