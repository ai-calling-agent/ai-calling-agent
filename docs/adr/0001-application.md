# 0001 — Application structure

**Decision recorded, engineering review pending.** Recorded 2026-12-31. The product owner selected React for the frontend and Python FastAPI for the backend in [#28](https://github.com/ai-calling-agent/ai-calling-agent/issues/28). Engineering review and validation remain open.

## Context

One business needs authenticated screens for agent configuration, manual voice, imports, campaign controls and reports. Contributors need to work on the frontend and backend in parallel while sharing a versioned API contract.

## Decision

Use one repository with a React frontend and a FastAPI backend. The frontend owns accessible screens, client state and browser interactions. The backend owns authentication, current permissions, team isolation, validation and durable business operations. Publish the OpenAPI contract for joint review.

Database hosting, authentication provider, background queue and deployment choices are tracked separately. Keep manual voice, simulation and live telephony separate. Live calling remains disabled.

## Alternatives and consequences

Django with server-rendered pages and focused JavaScript would reduce the number of build pipelines. React and FastAPI allow parallel UI and API ownership, at the cost of maintaining two build chains and coordinating schemas, authentication and error handling.

## Validation

- Start the application from a clean checkout using the documented local setup.
- Verify an authenticated page can load data through the documented API contract.
- Verify an unauthorized settings update is denied on the server.
- Restart a worker during a synthetic background task and verify durable recovery without duplicate execution.

Record evidence and remaining failures in the implementation tickets. Review frontend, backend and shared contract ownership with the engineering lead before accepting this ADR. No provider access or live calls are required for these checks.
