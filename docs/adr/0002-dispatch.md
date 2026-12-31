# 0002 — Durable campaign execution

**Proposed.** The engineering lead and reviewer responsible for dispatch safety should decide before queue implementation.

## Context

Operators may double-submit launches. Workers may crash after sending a request and before recording the response. Blind retries could contact someone twice.

## Proposal

Use PostgreSQL as the source of truth. Store one job per campaign and normalized lead, with separately numbered attempts. Claim due jobs in short transactions and release locks before network calls. Use expiring leases, a generation check for stale workers and a stable provider idempotency key for each attempt.

Recheck eligibility, suppression, pause state, calling window, rate and cost limits before every dispatch. Retry only confirmed transient failures within a cap. An ambiguous provider response requires reconciliation before another send. Deduplicate verified provider events and never discard safety events as stale.

## Alternative and test

A Redis-backed task queue adds operational work but may reduce polling pressure at scale. Benchmark it if measured queue lag justifies it. Test concurrent starts, two competing workers, an opt-out during retry wait and a crash immediately after an uncertain send. Verify no new call is authorized on uncertainty.
