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
