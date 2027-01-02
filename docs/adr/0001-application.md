# 0001 — Application structure

**Accepted on 2027-01-02.** The product owner selected React and Python FastAPI on 2026-12-31 in [#28](https://github.com/ai-calling-agent/ai-calling-agent/issues/28). Arham Nasir Khan confirmed the engineering decision in planning chat, including TypeScript for the React frontend. See [PR #88](https://github.com/ai-calling-agent/ai-calling-agent/pull/88) for the documentation review.

## Context

One business needs authenticated screens for agent configuration, manual voice, imports, campaign controls and reports. Contributors need to work on the frontend and backend in parallel while sharing a versioned API contract.

## Decision

Use one repository with a React frontend written in TypeScript and a FastAPI backend. The frontend owns accessible screens, client state and browser interactions. The backend owns authentication, current permissions, team isolation, validation and durable business operations. Backend contributors publish the generated OpenAPI schema. Frontend and backend contributors review changes together against typed requests, responses and error cases before integration. TypeScript helps detect contract drift during builds. The server still validates all inputs.

Database hosting, authentication provider, background queue and deployment choices are tracked separately. Keep manual voice, simulation and live telephony separate. Live calling remains disabled.

## Alternatives and consequences

Django with server-rendered pages and focused JavaScript would reduce the number of build pipelines. React and FastAPI allow parallel UI and API ownership, at the cost of maintaining two build chains and coordinating schemas, authentication and error handling.

## Validation

- Start the application from a clean checkout using the documented local setup.
- Verify an authenticated page can load data through the documented API contract.
- Verify a signed-in Admin without settings permission receives HTTP 403 on a direct update and the stored settings remain unchanged.
- Restart a worker during a synthetic background task and verify durable recovery without duplicate execution.

Runtime validation is outstanding. Track clean startup in #4, the React build in #66, authentication and denial in #6, contract testing in #43 and worker recovery in #18. Use synthetic data with live calling disabled.
