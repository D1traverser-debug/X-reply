# X Reply

An owner-controlled X discovery, filtering, research, reply-drafting and publishing system.

## Current status

The read-only discovery release is merged to main. It includes scheduled X recent-search discovery every 15 minutes, original-post/freshness filtering, candidate pre-ranking and persistent public-ID deduplication. Semantic review has a connected provider-neutral adapter and fail-closed validator, but no model provider is configured. Automated replies remain disabled by policy and implementation.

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

M1 read-only discovery release: merged to main. The deployment-triggered read-only run succeeded: X Recent Search returned 100 posts, 75 passed original-post and 10-minute freshness filters, and 148 public post IDs are now persisted in the seven-day deduplication ledger. The discovery workflow is active on a 15-minute schedule. Recurring cron execution still needs its first scheduled-run observation. The same main revision passed 32 tests and compileall. Semantic review is callable but no LLM provider is configured or wired into scheduled discovery. Publishing remains disabled.

## OAuth 2.0 refresh-token handling

The X OAuth client is implemented in `src/x_reply/oauth.py`. The
`python -m x_reply.refresh_auth` command exchanges the current refresh token,
exports the short-lived access token through GitHub Actions' GITHUB_ENV, and
stores any rotated refresh token using AES-GCM encryption in
`data/oauth_refresh_state.enc`. The encryption key is derived from the
GitHub-only X_CLIENT_SECRET, so the ciphertext can be committed to this public
repository without exposing the token. The command never prints token values.

**Not yet live-verified:** the refresh endpoint, token rotation, encrypted-state
commit and next-run restore lifecycle have not been exercised against X. Do not
enable unattended publishing until that end-to-end path is tested. The current
scheduled workflow remains read-only and does not refresh or publish.
