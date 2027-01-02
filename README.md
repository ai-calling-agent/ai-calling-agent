# AI Calling Agent

A single-business prototype for two questions. Can an operator test an AI agent by speaking into a browser? Can the same agent version be used to rehearse a campaign without calling anyone?

**Current status** — The local Docker stack runs FastAPI, a static status page, PostgreSQL, Redis, and a Celery worker. Follow the [local development guide](docs/development.md) to start and verify it. The demo features below are planned.

## Planned demonstration

| Mode | Operator action | Evidence of success |
| --- | --- | --- |
| Manual Test | Choose an agent version, press Start, allow microphone access, speak, mute and end. | A real browser conversation needs no phone number or contact list. Ending releases the microphone. No telephone job is created. |
| Simulation | Map a synthetic CSV, review exclusions, commit the import, confirm a campaign and exercise pause, resume and cancel. | Import alone queues nothing. Each eligible lead gets one job. Progress, history and exports identify simulated results. No external calls occur. |
| Live | Outside the first demonstration. | Remains disabled until technical, privacy, carrier and business approvals are documented separately. |

A mock voice response can test the UI. Only a witnessed two-way conversation can demonstrate real browser voice. Provider access and cost still need confirmation.

## Start here

1. Read the [prototype boundaries](docs/prototype.md) and [decision records](docs/adr/README.md).
2. Follow the [contributor guide](CONTRIBUTING.md) to check out the repository and verify a change.
3. Read the [security policy](SECURITY.md) before working with logs, fixtures or credentials. Use synthetic data only.
4. Follow the [code of conduct](CODE_OF_CONDUCT.md). Contributors using coding assistants should also read [AGENTS.md](AGENTS.md).
5. See the [environment settings](docs/environment-settings.md) for local development, CI, and staging.

The [checks workflow](.github/workflows/checks.yml) validates repository hygiene and scans for secrets. Green checks do not establish application readiness or authorize a deployment.
