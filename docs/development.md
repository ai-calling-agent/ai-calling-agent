# Local development

Run `docker compose up --build` from the repository root. Open
http://localhost:8000 for the UI or /docs for the API. The Compose database
password is for local development only.

Run migrations with `docker compose run --rm api alembic upgrade head`.
Stop services with `docker compose down`.

For local checks, use Python 3.12 in a virtual environment, install
backend/requirements.txt, then run `ruff check .`, `mypy app` and `pytest`
from backend. Run `npm run lint` and `npm run build` from frontend using Node 22.

For integration tests, set DATABASE_URL and REDIS_URL to disposable services,
run `alembic upgrade head`, then set INTEGRATION_TESTS=1 and run pytest.
The application workflow runs PostgreSQL and Redis services for these checks.

Docker builds include the frontend. Live calling and deployment remain disabled.
Hosting and deployment credentials require a separate decision.
