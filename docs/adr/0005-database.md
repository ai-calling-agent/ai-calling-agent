# 0005 — Database for the prototype

**Accepted on 2027-01-02.** Arham Nasir Khan approved Supabase PostgreSQL for hosted storage and Docker PostgreSQL for local development. The product owner selected Supabase PostgreSQL in [issue #30](https://github.com/ai-calling-agent/ai-calling-agent/issues/30). This decision concerns storage only. Authentication, provisioning and spending require separate review.

## Architecture

Keep campaign jobs, attempts, suppression and audit records in PostgreSQL. A worker must recover the current state from committed rows after losing its queue or restarting. Use database uniqueness constraints to prevent duplicate jobs and attempts. If suppression cannot be checked, defer dispatch.

Use [local Docker PostgreSQL](../development.md) for development and isolated tests. Use Supabase PostgreSQL for shared staging once approved. Keep one Alembic migration history across environments. Connect from trusted backend processes using private environment settings. Never put the database URL in browser code.

Use a migration role for schema changes and restricted runtime roles for API and worker operations. Limit each role to the tables and operations it needs. Enforce team boundaries on every user operation. Exclude schema changes and audit history edits from runtime privileges.

## Tradeoffs

Managed hosting reduces routine database operations but introduces provider limits, availability dependencies and recovery costs. Self-hosting PostgreSQL on a VPS would put patching, backups and recovery on the team. Keeping local tests independent of hosted services lets contributors work without shared credentials.

## Validation before staging

| Exercise | Expected evidence | Follow-up |
| --- | --- | --- |
| Migrate an empty local database and an earlier revision with fictional records. Restart the services. | Both reach the same revision. Records and unique keys survive. A repeated job insert fails. | [#4](https://github.com/ai-calling-agent/ai-calling-agent/issues/4), [#5](https://github.com/ai-calling-agent/ai-calling-agent/issues/5) |
| Run each role against allowed and denied operations. | Migrations succeed only with migration privileges. Runtime schema changes, audit rewrites and cross-team access are rejected. | [#6](https://github.com/ai-calling-agent/ai-calling-agent/issues/6), [#71](https://github.com/ai-calling-agent/ai-calling-agent/issues/71) |
| Exercise simultaneous API and worker transactions, then exhaust the test pool and restart the database. | Record peak connections, timeout behavior and recovery. No duplicate jobs or leaked transactions. | [#70](https://github.com/ai-calling-agent/ai-calling-agent/issues/70), [#71](https://github.com/ai-calling-agent/ai-calling-agent/issues/71), [#76](https://github.com/ai-calling-agent/ai-calling-agent/issues/76) |
| Back up fictional data and restore into a separate empty database with dispatch disabled. | Compare revision, counts, suppression flags, attempts and audit references. Record recovery time and data loss against approved targets. Never replay pending work during the drill. | [#70](https://github.com/ai-calling-agent/ai-calling-agent/issues/70), [#71](https://github.com/ai-calling-agent/ai-calling-agent/issues/71), [#81](https://github.com/ai-calling-agent/ai-calling-agent/issues/81) |

The current [SQLAlchemy helper](../../backend/app/db.py) creates an engine per invocation. Review engine lifetime per process and total connection limits across replicas before sizing the pool. Test the chosen connection mode with transactions and migrations separately.

## Pending operational approvals

Confirm project owner, region, data residency, plan cost and spending cap before provisioning. Assign backup ownership and agree on retention, recovery targets and restore drill frequency before storing real data. Keep live dialing disabled. No hosted resources have been provisioned by this record.
