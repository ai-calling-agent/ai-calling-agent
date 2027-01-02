# 0006 — Local development with Docker Compose

**Accepted on 2027-01-02.** Arham Nasir Khan approved Docker Compose for local development. [Issue #32](https://github.com/ai-calling-agent/ai-calling-agent/issues/32) calls for a repeatable setup on each developer’s machine.

## Default workflow

Keep the four services in [Compose](../../compose.yml). The API and Celery worker share an application image. The [Dockerfile](../../Dockerfile) builds the frontend in a Node stage and includes its static output in the API image. PostgreSQL and Redis remain internal to each local project. Use distinct Compose project names and nonconflicting host ports when running multiple checkouts.

Installing every service directly on each PC would require contributors to manage versions and startup order independently. Compose gives the team a common startup path and a single browser origin on port 8000. Frontend changes require a rebuild. A separate frontend development server would speed up UI iteration but requires another port and an API proxy or approved origins. Keep that optional if the team needs hot reload.

Use the [settings inventory](../environment-settings.md) for DATABASE_URL and REDIS_URL. Use local service addresses inside containers and fictional fixtures only. Never point local tests at staging. No provider credentials are needed. Keep manual voice, simulation and carrier dispatch separate.

## Acceptance checks

Follow the [developer guide](../development.md) on a clean checkout. These checks describe expected behavior.

1. Run `docker compose up --build --wait`. Check the four services and open the UI on localhost port 8000.
2. Run `docker compose exec -T api alembic upgrade head`. Verify the current revision matches the migration head. Run the integration test, Redis ping and worker ping separately because HTTP health alone cannot prove readiness.
3. Insert a fictional record in a disposable local database. Stop and restart the same containers. Verify the record survives and the worker reconnects.
4. In an isolated test, interrupt Redis and verify the worker check fails. Restore it and verify recovery. With no provider keys, verify live dispatch remains unavailable and no external requests occur.

## Follow-up

Track startup and persistence in [#4](https://github.com/ai-calling-agent/ai-calling-agent/issues/4), UI integration in [#66](https://github.com/ai-calling-agent/ai-calling-agent/issues/66) and staging infrastructure in [#74](https://github.com/ai-calling-agent/ai-calling-agent/issues/74). Cloudflare Pages and VPS deployment remain separate. Confirm hosting vendor, region, spending cap and operational owner before provisioning.
