# Local authentication and test email

This workflow runs Supabase, PostgreSQL, the application and a captured email
mailbox on the developer's computer. It requires Docker Desktop or Docker
Engine, Node/npm for the pinned Supabase CLI, and Python 3 for the fixture
check. No hosted Supabase account, Google account or external SMTP service is
required. Use fictional data only.

## Database and security design

The authentication workflow uses the PostgreSQL instance started by the
Supabase CLI. Supabase manages its `auth` schema; the application's existing
Alembic migrations own the application schema. The normal `compose.yml`
workflow starts a **separate** PostgreSQL database. These databases do not
synchronize; use one workflow for a given local test and do not expect data in
one to appear in the other. Never point these local commands at hosted data.

Supabase CLI 3.8.0 uses PostgreSQL 17; standard Compose currently uses
PostgreSQL 16. This is not a migration of an existing database. The hosted
version remains to be determined. Public and anonymous signup are disabled.
The local lockdown script revokes API-role table and sequence privileges and
enables row-level security on application tables. It defines no access policies:
the API roles are denied until those are designed. Run it before and after
every Alembic upgrade, including the first; newly created tables do not
automatically inherit row-level security. This local setup is not a substitute
for reviewed, versioned authorization policies in staging or production.
The local FastAPI connection uses the PostgreSQL owner and therefore bypasses
row-level security; server-side authorization is still required before the
application can expose protected operations.
The test's Admin row is a fixture, not an implementation of the application's
Admin permissions or policy checks, which belong to issue #6 and ADR 0004.
The current application does not yet provide a login or password-reset screen;
the check below exercises Supabase Auth directly. Future UI work will use the
project's approved designs.

| Service | Local port |
| --- | --- |
| Application API | 8001 (IPv4 loopback) |
| Supabase API | 55421 |
| Supabase PostgreSQL | 55422 |
| Captured email mailbox | 55424 |
| Supabase shadow database, when used | 55420 |

Local CLI keys and connection strings are credentials even though they only
protect a disposable environment. The CLI prints them: do not paste its raw
startup or status output, email contents, tokens or passwords into shared logs,
issues, screenshots or commits. Never use a local service-role key in a
browser or a deployed environment.

## Prepare and start

On Docker Desktop, set the network port binding behavior to **Localhost by
default** before starting. A dedicated bridge with a loopback binding option
alone did not reliably restrict Docker Desktop listeners on the development
PC. This Docker Desktop setting applies to the host and can affect other
projects. On any platform, verify listeners after starting; stop if the
services are reachable on a wildcard or non-loopback address. See
[Docker Desktop networking](https://docs.docker.com/desktop/features/networking/)
and [Docker port publishing](https://docs.docker.com/engine/network/port-publishing/).

From the repository root, check that the ports listed above are free. Create
the dedicated network once; if it already exists, reuse it after inspecting
its name and options:

```sh
docker network create --driver bridge --opt com.docker.network.bridge.host_binding_ipv4=127.0.0.1 ai-calling-agent-local-auth-private
npx --yes supabase@3.8.0 start --network-id ai-calling-agent-local-auth-private
docker compose -p ai-calling-agent-auth -f compose.supabase.yml up --build --wait
docker cp supabase/local-lockdown.sql supabase_db_ai-calling-agent-local-auth:/tmp/issue69-local-lockdown.sql
docker exec supabase_db_ai-calling-agent-local-auth psql -U postgres -d postgres -v ON_ERROR_STOP=1 -f /tmp/issue69-local-lockdown.sql
docker compose -p ai-calling-agent-auth -f compose.supabase.yml exec -T api alembic upgrade head
docker exec supabase_db_ai-calling-agent-local-auth psql -U postgres -d postgres -v ON_ERROR_STOP=1 -f /tmp/issue69-local-lockdown.sql
```

Inspect `docker ps` and the host's actual listeners. On Windows:

```powershell
Get-NetTCPConnection -LocalPort 8001,55421,55422,55424 -State Listen |
  Select-Object LocalAddress,LocalPort
```

The expected addresses are `127.0.0.1` and, where enabled, `::1`; `8001` is
IPv4 only. Check other published services as well. On Linux, use `ss -ltn`.
The mailbox interface is at `http://127.0.0.1:55424`; it captures rather than
sends the local Auth email. Keep its contents private.

## Verify and stop

Run the synthetic fixture and authentication check from the repository root:

```sh
python scripts/check_local_auth.py
docker compose -p ai-calling-agent-auth -f compose.supabase.yml exec -T -e INTEGRATION_TESTS=1 api pytest -q -p no:cacheprovider
```

The first command checks that signup is disabled, creates a temporary fictional
Auth user and matching application Admin/team records, signs in, captures a
reset email, changes the password, rejects the old password and a replayed
reset link, signs out, checks refresh-token revocation, and restarts **this
local Supabase project** to verify persistence. It removes the fixture and its
captured email on the successful path. It checks the local project ID and
exact loopback URLs, and suppresses secret-bearing command output. A failure
may leave a fixture or captured email for manual cleanup. Do not run it against
a shared or hosted project. The test does not prove authorization or MFA.

To stop while preserving this project's local data, run:

```sh
docker compose -p ai-calling-agent-auth -f compose.supabase.yml stop
npx --yes supabase@3.8.0 stop --project-id ai-calling-agent-local-auth
```

To resume, run the Supabase `start` command above, then
`docker compose -p ai-calling-agent-auth -f compose.supabase.yml start --wait`.
Verify bindings again. Do not use `supabase stop --all` or `--no-backup`: they
can affect other local projects or remove data. The dedicated Docker network
remains available for the next start.
