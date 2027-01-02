# Architecture decisions

A proposal guides discussion. It becomes accepted only after the responsible human records the decision, date, reason and review link. Preserve the history by superseding an accepted record when the direction changes.

| Record | Status | Decision needed |
| --- | --- | --- |
| [0001 — Application structure](0001-application.md) | Accepted | React with TypeScript and Python FastAPI. Runtime checks tracked separately. |
| [0002 — Durable campaign execution](0002-dispatch.md) | Proposed | Agree on retry and recovery semantics. |
| [0003 — Voice and phone boundaries](0003-voice.md) | Accepted | Separate browser voice, offline simulation and disabled carrier dispatch. |
| [0007 — Email login](0007-authentication.md) | Accepted | Supabase manages sessions. FastAPI checks access on every protected request. |
| [0004 — Admin permissions and team boundaries](0004-admin-permissions.md) | Accepted | Account creation and permission editing require separate grants. |

For new records include context, alternatives, recommendation, consequences, a validation test and who can accept it. Use the next unused number.
