# 0001 — Application structure

**Proposed.** The engineering lead and product owner should decide before application scaffolding.

## Context

One business needs authenticated screens for agent configuration, manual voice, imports, campaign controls and reports. The team needs repeatable setup without separate release processes for every screen.

## Proposal

Keep one repository. Evaluate a Django application with server-rendered pages, focused JavaScript for WebRTC and progress updates, PostgreSQL, and a worker process sharing the domain layer. Use separate permissions for schema migration and runtime operations.

The alternative is React with a FastAPI service. This may fit an experienced frontend team or an independently consumed API. It introduces an extra build chain and requires deliberate coordination of authentication and API contracts.

## Tradeoff and test

A shared codebase simplifies deployment but couples releases. Before choosing, demonstrate a clean local start, an authenticated page, a denied settings update, and a background task that survives a restart. Record team experience and maintenance cost. No framework or hosting service is committed by this proposal.
