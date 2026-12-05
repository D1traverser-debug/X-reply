# Validation plan

## Verified checks

- Offline regression suite: 32 tests passed on the current integration PR head.
- Python compileall passed on the same PR head.
- Live read-only GitHub Actions acceptance confirmed account identity and recent-search access.
- First deployment-triggered discovery run fetched 100 posts; 75 passed the 10-minute original-post filters; 148 public post IDs are persisted in the ledger.

## M0 deterministic checks
- Original post classification from structured X API fields.
- Exact 10-minute freshness boundary.
- Future-dated posts rejected.
- Stable post-ID deduplication.
- Publishing disabled by default.

## M1 integration checks
- X recent-search response parsing.
- Pagination and rate-limit handling.
- Correct author and post metadata expansion.
- Credential rejection and token-scope verification.
- Post creation response and reply ID persistence.
- Timeout reconciliation without duplicate publishing.

## M2 operational checks (not yet accepted)
- Scheduled execution cadence and delayed-run recovery.
- Durable ledger across workflow runs.
- Candidate quality and source fidelity review.
- End-to-end authorized test account publishing.
- Owner-confirmed acceptance before enabling unattended publishing.

## Read-only credential acceptance

Run `verify-x-auth` with the expected X username. The account and recent-search
probes are independent. A mismatch fails acceptance, even if an access token
authenticates successfully. The workflow publishes no posts, does not refresh
tokens, and emits only sanitized status codes, not identities or credentials.
Both probes passing is read-side evidence only: it does not prove write scope,
reply entitlement, recipient opt-in, durable state, or an operational deployment.


## Discovery pre-ranking

The scheduled discovery job uses X Recent Search with a broad English query
unless an explicit `X_SEARCH_QUERY` repository variable is provided. It rejects
replies, quotes and reposts using structured relationship fields, enforces the
10-minute age window, attaches author/public engagement metadata, and ranks
candidates with transparent deterministic signals.

The score is a **pre-ranking heuristic only**. It is not a semantic judgment
that a post is excellent, relevant to the account, factually sound, or worth a
reply. A configurable JSON model adapter, review validator and editorial prompt
contract now exist, but no provider credentials are configured and no scheduled
semantic-review call is wired. Candidate quality, author/context research,
source verification and reply drafting therefore remain unverified.


## Persistent discovery state

Scheduled discovery stores only public source-post IDs and UTC timestamps in
data/discovery_state.json. The scheduled workflow serializes runs and commits
state only when new candidates are recorded. Entries expire after seven days.
Corrupt state fails closed rather than silently resetting deduplication.
The state file contains no OAuth tokens, DMs or private account data.


## Current implementation boundary

Implemented in the active integration branch:
- X Recent Search client with relevancy sort and author/post context fields.
- Original-post and freshness filtering.
- Transparent pre-ranking signals (not a final quality decision).
- Persistent seven-day deduplication using public post IDs only.
- Configurable model adapter and fail-closed review validator.
- Reply research standard and structured two-pass prompt contract.

Not yet implemented or independently verified:
- model-provider credential setup and live semantic-review execution;
- source-link retrieval and factual verification;
- account-specific topical-fit calibration from a private, owner-approved profile;
- opt-in recipient detection and opt-out state;
- X's prior written approval for an AI reply bot;
- publish authorization, end-to-end publish test and unattended release;
- refresh-token rotation persistence for the OAuth account.


## Policy release gate

See [X_AUTOMATION_COMPLIANCE.md](X_AUTOMATION_COMPLIANCE.md). The initial
release is read-only discovery. Automated replies to arbitrary keyword-search
results are prohibited as unsolicited automation. AI-powered automated reply
deployment additionally requires prior written and explicit X approval.
