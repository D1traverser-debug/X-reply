# Architecture

## Current M0 boundaries

1. Discovery obtains candidate posts from the X API.
2. Filtering accepts only original standalone posts inside the freshness window.
3. Research and writing create a source-grounded English draft plus Chinese rationale.
4. Review checks factual grounding, relevance, tone, safety and duplication.
5. Publishing is a separate effect boundary and is disabled by default.
6. SQLite records candidate state and prevents duplicate processing.

The components are deliberately small Python modules, not separate agents or services.

## Time-window semantics

The owner requirement is a 10-minute freshness window and a 15-minute schedule. These values do not cover each other: a scheduler that runs every 15 minutes can miss posts between runs if it only asks for the last 10 minutes. The production design must therefore distinguish:
- eligibility: post age is no more than 10 minutes at evaluation time;
- recovery: overlap/re-fetch after delayed or failed runs;
- deduplication: source post ID is unique in the local ledger.

A recovery pass must not silently expand the 10-minute eligibility rule.

## State model

discovered -> filtered -> drafted -> approved -> publish_attempted -> published

Terminal/exception states include rejected, failed, needs_review, and publish_unknown. A timeout after sending is publish_unknown, not an automatic retry, until the platform response can be reconciled.

## Public repository rule

No credentials, private account data, private messages, private preference files or raw owner conversation may be committed.
