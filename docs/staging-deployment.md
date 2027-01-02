# Staging deployment

The manual Deploy staging workflow publishes an image to GHCR and updates a
pre-provisioned staging server. It runs only from main. No production deployment
or live calling is enabled.

## Server setup

1. Provision a Linux host with Docker and Compose, a TLS reverse proxy and
   network access to PostgreSQL and Redis. Hosting costs and provider selection
   require a separate decision.
2. Create `/opt/ai-calling-agent` and copy `compose.staging.yml` from the
   reviewed revision there. Use the [staging example](../.env.staging.example)
   to create `.env.staging` on the server. Replace the placeholders with the
   approved staging PostgreSQL and Redis URLs and restrict access to the file.
   Configure the host's Docker credentials with read access to the GHCR image.
3. Allow the deployment SSH user to access Docker. Docker access grants
   substantial host privileges. Use a dedicated staging host and key.
4. In GitHub, create the staging environment and configure required reviewers
   where supported. Configure the four SSH secrets listed in the
   [environment settings](environment-settings.md#staging). Obtain the
   staging host key through a trusted channel.

## Release

After review and merge, refresh the server's `compose.staging.yml`. The
workflow uses the server's copy. Run Deploy staging from `main` in Actions and
approve the environment if required. The workflow checks the SSH secret names
before publishing the commit-tagged image. On the server, it validates Compose
quietly before pulling that image, applying migrations, and starting services.

Verify `/health` and the UI through the reverse proxy and verify the worker
responds through Redis. For rollback, assess migration compatibility first.
Set `AGENT_IMAGE` to the previously verified image tag and use
`docker compose --env-file .env.staging -f compose.staging.yml` for Compose
commands. Database rollback requires a separate recovery plan.
