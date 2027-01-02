# Cloudflare Pages preview

[Issue #67](https://github.com/ai-calling-agent/ai-calling-agent/issues/67) covers the first synthetic preview. GitHub Actions owns builds and uploads. [Account readiness](cloudflare-account.md) records the Free plan approval.

## Delivery

Use GitHub Actions and Cloudflare Pages Direct Upload, using the Wrangler CLI pinned to 4.162.0 because this repository restricts third-party actions. GitHub builds the frontend and uploads the resulting static files. No Cloudflare GitHub app installation is needed. Run deployment only after the required checks pass. Keep automatic private PR previews in #68 and production releases under separate approval.

| Setting | Value |
| --- | --- |
| Working directory | frontend |
| Install | npm ci |
| Build | npm run build |
| Output | frontend/dist |
| Node | 22, matching application checks |
| Production branch | main, no automatic production deployment in #67 |

VITE_API_BASE_URL is public build-time configuration. Set it only to an approved HTTPS staging API origin. Never place credentials in VITE_ variables. The first preview uses synthetic content and does not require a live API.

## Owner setup

1. Approve creation of a Pages project on the Free plan and a public synthetic preview. Confirm the project name is available.
2. Create a Cloudflare API token limited to Cloudflare Pages Edit on the intended account. This permission can modify Pages projects in that account. Store it and the account ID as GitHub environment secrets named CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID. Keep values out of source, logs and chat.
3. Restrict the preview environment to trusted branches and use an owner approval gate for the first upload. Configure secrets through the approved channel. Do not make them available to forks or untrusted code.
4. After approved deployment, verify HTTPS, assets and direct refresh of /test-route. Record the URL and commit in #67. Cloudflare may need time to issue the initial certificate.

## Recovery

Stop the deployment workflow if a preview is incorrect. Redeploy the previously verified build to the preview branch or remove the erroneous preview in the dashboard after owner approval. Do not change production or billing.

## First run

The Application checks workflow runs the upload job only for the owner-authored internal PR from docs/67-cloudflare-preview. After frontend, backend and Docker succeed, the owner checks ci and gitleaks on the same revision before approving the preview environment. Verify the diff before releasing secrets. The preview environment allows PR merge refs and requires owner review.

The job sets VITE_SYNTHETIC_PREVIEW=true to skip the health request. It creates the ai-calling-agent Direct Upload project if absent and uploads frontend/dist to preview-67. Check the deployment link for the synthetic label and the /test-route marker after reload. Expect no API traffic. Never approve this job for a different revision without reviewing it again.
