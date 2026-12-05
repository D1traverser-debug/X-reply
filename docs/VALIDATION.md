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
