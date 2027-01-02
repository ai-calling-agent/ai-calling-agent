# Local development

## Prerequisites

- Windows: install Git and Docker Desktop, start Docker Desktop in Linux
  container mode, and run the commands below in PowerShell from the checkout.
- Linux: install Git, Docker Engine, and the Docker Compose plugin. Start the
  Docker daemon and make sure your user can run `docker info`.
- On either platform, check `git --version`, `docker compose version`, and
  `docker info`. The Docker build supplies Node 22 and Python 3.12. Install
  those versions on the host only for checks you run outside Docker.

Compose needs host port `8000` for the UI and API. Check for an existing
listener with `Get-NetTCPConnection -LocalPort 8000 -State Listen` in
PowerShell or `ss -ltn 'sport = :8000'` on Linux. PostgreSQL and Redis stay on
the Compose network. Use fictional data and the bundled local database and
broker for this setup.

## Start and verify

Run from the repository root:

```sh
docker compose up --build --wait
docker compose exec -T api alembic upgrade head
docker compose ps
```

Open [the UI](http://localhost:8000/) and confirm it shows **API available**.
[OpenAPI docs](http://localhost:8000/docs) describe the current API. Check the
API, migration, Redis broker, and Celery worker:

```sh
curl --fail http://localhost:8000/health
docker compose exec -T api alembic current
docker compose exec -T redis redis-cli ping
docker compose exec -T worker celery -A app.worker:celery inspect ping
docker compose exec -T -e INTEGRATION_TESTS=1 api pytest -q -p no:cacheprovider
```

In Windows PowerShell, use `curl.exe` for the health command. Expect
`{"status":"ok"}`, migration `589fd11c4a7c (head)`, Redis `PONG`, and a Celery `pong`
from one worker. `/health` checks the API process. The integration test
checks the database schema and Redis. The Celery ping checks that a worker
can respond through the broker.

## Stop, restart, and reset

Use `docker compose stop` and `docker compose start --wait` to pause and
resume the existing containers, including their local database data. Repeat the
health, migration, and worker checks after starting. To check persistence in
a fresh, disposable database, insert one fictional row, then query it after a
stop/start cycle:

```sh
docker compose exec -T db psql -U agent -d agent -c "INSERT INTO agent_profiles (name) VALUES ('DEMO restart check');"
docker compose stop
docker compose start --wait
docker compose exec -T db psql -U agent -d agent -c "SELECT id, name FROM agent_profiles WHERE name = 'DEMO restart check';"
```

The database uses a volume created by the PostgreSQL image. Use stop/start
when you need to keep its data. For an intentional reset of your disposable
local stack, confirm the Docker context and project with `docker context show`
and `docker compose ps -a` first. Save anything you need, then run
`docker compose down --volumes` to remove that project's containers and
volumes. Run the startup and migration commands again to create a fresh local
database.

## Troubleshooting

- Engine unavailable: start Docker Desktop or the Linux Docker daemon and
  retry `docker info`. Confirm the engine reports `OSType: linux`.
- Port already in use: identify the listener before stopping anything. If
  the port belongs to your running Compose project, reuse that instance.
- Build or service failure: read the build output and run `docker compose ps -a`
  followed by `docker compose logs --tail 100 api worker db redis`.
- Migration or worker check fails: confirm `db` and `redis` are healthy in
  `docker compose ps`. Retry the migration and worker ping after dependencies
  are ready. Keep credentials and real data out of shared logs.
- Lint or type-check cache permission error inside the API container: run
  `docker compose exec -T api ruff check --no-cache .` or
  `docker compose exec -T api mypy --cache-dir /tmp/ai-calling-agent-mypy app`.
  The application runs as an unprivileged user and cannot write to `/app`.

## Checks outside Docker

For local checks, use Python 3.12 in a virtual environment, install
backend/requirements.txt, then run `ruff check .`, `mypy app` and `pytest`
from backend. Run `npm run lint` and `npm run build` from frontend using Node 22.
Run `npm ci` in `frontend` first to install the locked dependencies. `npm run dev`
starts Vite with local `/health` and `/api` requests proxied to FastAPI on port
8000. The production build writes to `frontend/dist` and the Docker image serves
it through FastAPI. `VITE_API_BASE_URL` optionally specifies a public API origin
at build time; leaving it unset uses the browser's current origin. Vite embeds
this value in browser assets, so it must never contain a secret. A separate API
origin needs its own approved CORS configuration.
For a Docker image, pass a public value with
`docker build --build-arg VITE_API_BASE_URL=https://api.example.invalid -t ai-calling-agent:local .`.
Replace the example origin with the approved API origin when needed.

To check direct navigation, open `/test-route` on the local app after building.
The route displays a frontend route check while `/health`, `/docs`, and `/api`
remain reserved for backend routes. Register future FastAPI routes before the
frontend mount in `app/main.py` so the mount does not intercept them. Google
Stitch designs will guide the subsequent UI work.

For integration tests, set DATABASE_URL and REDIS_URL to disposable services,
run `alembic upgrade head`, then set INTEGRATION_TESTS=1 and run pytest.
The application workflow runs PostgreSQL and Redis services for these checks.

The [application workflow](../.github/workflows/application.yml) also builds
the Docker image and validates the Compose file.
