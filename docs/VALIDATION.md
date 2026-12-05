# Validation plan

## M0 deterministic checks
- Original post classification from structured X API fields.
- Exact 10-minute freshness boundary.
- Future-dated posts rejected.
- Stable post-ID deduplication.
- Publishing disabled by default.

## M1 integration checks (not yet run)
- X recent-search response parsing.
- Pagination and rate-limit handling.
- Correct author and post metadata expansion.
- Credential rejection and token-scope verification.
- Post creation response and reply ID persistence.
- Timeout reconciliation without duplicate publishing.

## M2 operational checks (not yet run)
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
reply. No AI semantic reviewer is wired yet. Candidate quality, author/context
research, source verification and reply drafting remain unimplemented.


## Persistent discovery state

Scheduled discovery stores only public source-post IDs and UTC timestamps in
data/discovery_state.json. The scheduled workflow serializes runs and commits
state only when new candidates are recorded. Entries expire after seven days.
Corrupt state fails closed rather than silently resetting deduplication.
The state file contains no OAuth tokens, DMs or private account data.
