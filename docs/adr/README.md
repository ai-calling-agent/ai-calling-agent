# Architecture decisions

A proposal guides discussion. It becomes accepted only after the responsible human records the decision, date, reason and review link. Preserve the history by superseding an accepted record when the direction changes.

| Record | Status | Decision needed |
| --- | --- | --- |
| [0001 — Application structure](0001-application.md) | Accepted | React with TypeScript and Python FastAPI. Runtime checks tracked separately. |
| [0002 — Durable campaign execution](0002-dispatch.md) | Proposed | Agree on retry and recovery semantics. |
| [0003 — Voice and phone boundaries](0003-voice.md) | Proposed | Confirm provider access and approval gates. |
| [0004 — Admin permissions and team boundaries](0004-admin-permissions.md) | Accepted | Account creation and permission editing require separate grants. |
| [0005 — Database for the prototype](0005-database.md) | Accepted | Supabase PostgreSQL for hosted storage and Docker PostgreSQL for local development. |

For new records include context, alternatives, recommendation, consequences, a validation test and who can accept it. Use the next unused number.
