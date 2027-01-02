# 0002 — Durable campaign execution

**Accepted on 2027-01-02.** Arham Nasir Khan approved Redis as the broker and Celery for background jobs and scheduling. PostgreSQL owns durable job state. Live dispatch requires a separate safety review.

## Context

Operators may double-submit launches. Workers may crash after sending a request and before recording the response. Blind retries could contact someone twice.

## Decision

Use PostgreSQL as the source of truth. Store one job per campaign and normalized lead, with separately numbered attempts. Claim due jobs in short transactions and release locks before network calls. Use expiring leases, a generation check for stale workers and a stable provider idempotency key for each attempt.

Recheck eligibility, suppression, pause state, calling window, rate and cost limits before every dispatch. Retry only confirmed transient failures within a cap. An ambiguous provider response requires reconciliation before another send. Deduplicate verified provider events and never discard safety events as stale.

## Worker and broker choice

[Issue #31](https://github.com/ai-calling-agent/ai-calling-agent/issues/31) records the choice to use the [existing Celery worker](../../backend/app/worker.py) with Redis as the broker. Send job identifiers only. PostgreSQL retains job state, attempt history, retry deadlines and suppression rules. A scheduled task scans committed due rows and republishes missing work after a broker outage. Duplicate messages are safe only when the worker claims the current generation atomically and skips finished, stale or already claimed jobs.

Before an external request, persist the attempt and mark it as sending. On restart, treat an interrupted send as uncertain. Reconcile it against the provider before another attempt. If no authoritative result exists, hold for review. A lease expiry alone cannot authorize a second send.

A PostgreSQL polling worker would reduce the number of services but require the team to maintain its own scheduling and delivery loop. Celery fits the Python service already in the repository. Operating Redis and monitoring queue lag, failed jobs and expired leases adds work.

## Verification plan

Use synthetic records, a fake transport and disabled external traffic.

| Exercise | Expected result |
| --- | --- |
| Submit the same launch twice and deliver the job to competing workers. | One job and one simulated send. A stale worker cannot overwrite the result. |
| Restart a worker before sending, then separately after an uncertain send. | Unsent work recovers after lease expiry. Uncertain work stays on hold until reconciled. |
| Lose a queued message and restore Redis. | The periodic scan recovers due work without replaying completed jobs. |
| Opt out or pause during retry wait. | Suppression prevents another attempt. Paused jobs remain idle until resume and a fresh eligibility check. |
| Return confirmed transient failures repeatedly. | Retries stop at the configured cap. Permanent failures never retry. |

Follow up in [job execution](https://github.com/ai-calling-agent/ai-calling-agent/issues/18), [offline simulation](https://github.com/ai-calling-agent/ai-calling-agent/issues/19) and [staging workers](https://github.com/ai-calling-agent/ai-calling-agent/issues/76). Confirm hosting cost, monitoring ownership, retry caps and concurrency before staging. Carrier approval remains separate.
