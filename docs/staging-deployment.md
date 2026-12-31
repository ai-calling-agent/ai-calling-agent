# Staging deployment

The manual Deploy staging workflow publishes an image to GHCR and updates a
pre-provisioned staging server. It runs only from main. No production deployment
or live calling is enabled.

## Server setup

1. Provision a Linux host with Docker and Compose, a TLS reverse proxy and
   network access to PostgreSQL and Redis. Hosting costs and provider selection
   require a separate decision.
2. Create /opt/ai-calling-agent and copy compose.staging.yml there. Create
   .env.staging on the server with DATABASE_URL and REDIS_URL pointing to
   staging services. Restrict file access. Configure the server's Docker
   credentials with read access to the private GHCR package.
3. Allow the deployment SSH user to access Docker. Docker access grants
   substantial host privileges. Use a dedicated staging host and key.
4. In GitHub, create the staging environment and configure required reviewers
   where supported. Add STAGING_SSH_HOST, STAGING_SSH_USER, STAGING_SSH_KEY
   and STAGING_KNOWN_HOSTS as environment secrets. Obtain the host key through
   a trusted channel.

## Release

After review and merge, run Deploy staging from main in Actions. Approve the
environment if required. The workflow pulls the commit-tagged image, applies
migrations and starts the services. Verify /health and the UI through the
reverse proxy. Check logs for failures. For rollback, assess migration
compatibility and deploy a previously verified image tag using the same
Compose file. Database rollback requires a separate recovery plan.
