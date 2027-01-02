# Environment settings

## Local development

Run `docker compose up --build --wait` from the repository root. The local
[Compose file](../compose.yml) supplies disposable PostgreSQL and Redis settings.
The browser uses `http://localhost:8000` and fetches `/health` from the same
origin. PostgreSQL and Redis stay on the Compose network.

| Setting | Owner and source | Required for | Classification |
| --- | --- | --- | --- |
| `DATABASE_URL` | Backend maintainers. Set by Compose for the API. | Alembic, database access, and integration tests. | Disposable fixture in Compose. Treat credential-bearing overrides as secrets. |
| `REDIS_URL` | Backend maintainers. Set by Compose for the API and worker. | Worker broker and integration tests. The standalone worker defaults to `redis://localhost:6379/0` when unset. | Local service address. Treat authenticated overrides as secrets. |
| `POSTGRES_USER`, `POSTGRES_DB` | Backend maintainers. Set by Compose for the local PostgreSQL image. | Initialize the disposable database and match `DATABASE_URL`. | Fixture identifiers. |
| `POSTGRES_PASSWORD` | Backend maintainers. Set by Compose for the local PostgreSQL image. | Initialize the disposable database and match `DATABASE_URL`. | Disposable fixture. Use a separate secret for any provisioned database. |
| `INTEGRATION_TESTS` | Developer running pytest. | Optional. Set `1` to run the integration test, or leave unset or empty to skip it. Any nonempty value opts in. | Test flag. |

Use [`.env.example`](../.env.example) as a reference when running backend commands
directly against developer-managed disposable services. Supply the values to
the process environment explicitly. The example's loopback endpoints apply to
host-run commands. Containers reach `db` and `redis` over the Compose network.

## CI

The [Application checks workflow](../.github/workflows/application.yml) creates
disposable services for the backend job, builds the static frontend, and checks
both Compose configurations without deploying. The
[Repository checks workflow](../.github/workflows/checks.yml) checks repository
hygiene and scans Git history for secrets.

| Setting | Owner and source | Required for | Classification |
| --- | --- | --- | --- |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Backend maintainers. Set on the CI job's PostgreSQL container. | Bootstrapping the test database. | Disposable fixtures. |
| `DATABASE_URL`, `REDIS_URL` | Backend maintainers. Set by the backend job. The job reaches both test services via runner loopback. | Migration checks and integration tests. | Disposable fixture URLs. |
| `INTEGRATION_TESTS` | CI maintainers. Set by the backend job. | `1` enables the integration test in CI. | Test flag. |
| `AGENT_IMAGE` | CI maintainers. Set only for the staging Compose validation step. | Resolving the staging image field during validation. | Fictional image reference for static validation. |
| `github.event.pull_request.number`, `github.ref`, `github.sha` | GitHub Actions. | Deriving concurrency groups in the two check workflows. | Run metadata. |
| `RUNNER_TEMP`, `GITHUB_WORKSPACE` | GitHub Actions. | Locating the scanner download and checkout for Gitleaks. | Runner paths. |

For example, the backend job's connections and test flag have this shape. The
workflow provides the actual disposable values. Keep the placeholders or use
synthetic values in shared examples.

```yaml
DATABASE_URL: postgresql+psycopg://REPLACE_USER:REPLACE_PASSWORD@127.0.0.1:5432/REPLACE_DATABASE
REDIS_URL: redis://127.0.0.1:6379/0
INTEGRATION_TESTS: '1'
```

## Staging

Use the private `.env.staging` file on the staging server for connections.
Configure deployment access in the GitHub `staging` environment. The browser
receives neither connection URLs nor deployment settings.

| Setting | Owner and source | Required for | Classification |
| --- | --- | --- | --- |
| `DATABASE_URL` | Database owner. Set in the server's `.env.staging`. | API database access and the current Alembic migration step. | Secret connection URL. |
| `REDIS_URL` | Staging infrastructure owner. Set in `.env.staging`. | Worker broker, and supplied to the API for backend checks. | Secret connection URL. |
| `AGENT_IMAGE` | Release owner. The workflow passes the GHCR image tagged with its commit SHA. | Selecting the reviewed API and worker image. | Image reference. |
| `STAGING_SSH_HOST`, `STAGING_SSH_USER` | Staging infrastructure owner. GitHub `staging` environment secrets. | Connecting to the approved staging deployment account. | Restricted host and account identifiers. |
| `STAGING_SSH_KEY` | Staging infrastructure owner. GitHub `staging` environment secret. | Authenticating the deployment account. | Private key. |
| `STAGING_KNOWN_HOSTS` | Staging infrastructure owner. GitHub `staging` environment secret. | SSH host verification. Use the approved known-hosts entry. | Restricted host identity metadata. |
| `GITHUB_TOKEN` | GitHub Actions. Mapped to `GH_TOKEN` only in the publish step. | Publishing to GHCR with `packages: write`. | Ephemeral secret token. |
| `GITHUB_REPOSITORY`, `GITHUB_SHA`, `GITHUB_ACTOR`, `github.ref` | GitHub Actions. | Deriving the image tag and registry login, and checking that the run is from `main`. | Run metadata. |
| Host registry credentials | Staging infrastructure owner. Configure the host's Docker client. | Pulling the approved image when the package requires authentication. | Read-only registry credentials. |

Copy [`.env.staging.example`](../.env.staging.example) to `.env.staging` on the
server and replace its fictional values. Use the approved provider's URL
formats, TLS settings, and CA configuration. Keep the file and the SSH
credentials out of Git, image build inputs, client bundles, and logs. The
deployment workflow clears inherited `DATABASE_URL` and `REDIS_URL` before
loading the server file. For manual Compose commands, clear those exported
overrides because Compose gives shell variables precedence over the env file.

Docker excludes the env files from the build context. The repository check
rejects a tracked `.env.staging`. The workflow checks the four SSH values
before publishing. On the host,
Compose checks that `AGENT_IMAGE`, `DATABASE_URL`, and `REDIS_URL` are present
before pulling the image, migrating the database, or starting services. These
checks report setting names without printing values. They check presence.
The migration and worker checks verify database and broker connectivity.

## Verify configuration without deployment

```sh
docker compose config --quiet
AGENT_IMAGE=ghcr.io/example-org/example-repo:0000000000000000000000000000000000000000 \
  docker compose --env-file .env.staging.example -f compose.staging.yml config --quiet
```

In PowerShell, set `$env:AGENT_IMAGE` in the session before running the second
Compose command and clear it afterward. For a negative test, use a disposable
copy of the staging example and remove or blank one required setting. Run the
same check with the copy's path and confirm Compose exits nonzero and identifies
the missing setting. To check a missing image, use the complete example and a
shell where `AGENT_IMAGE` is unset. Use `config --quiet` with real staging
settings because the full rendered configuration can expose credentials.

Voice and carrier integration are pending. Local development, CI, and staging
use the same API and worker scaffold with telephony disabled. `/health` checks
the API process. Run the database migration and Redis and worker checks
separately. See the [local development guide](development.md) and the
[staging deployment guide](staging-deployment.md).

For configuration behavior, see the [Docker Compose interpolation reference](https://docs.docker.com/compose/how-tos/environment-variables/variable-interpolation/)
and [GitHub Actions environment secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets#creating-secrets-for-an-environment).
