# Cloudflare Pages account readiness

[Setup issue #65](https://github.com/ai-calling-agent/ai-calling-agent/issues/65) covers ownership and access. The first preview belongs to [#67](https://github.com/ai-calling-agent/ai-calling-agent/issues/67) after the frontend is ready.

## Current evidence

On 2027-01-02 the repository had no GitHub deployment records or repository Actions secrets named with CLOUDFLARE or a CF_ prefix. The reviewed main branch documentation and workflows did not identify a Pages project. These checks cannot rule out a dashboard project, external CI or organization-level configuration. Dashboard verification requires a signed-in owner.

## Owner verification

On 2027-01-02 the owner signed in to the team Cloudflare account and confirmed responsibility for account ownership and release approval. The Workers & Pages dashboard displayed no projects. The owner approved the Free plan after reviewing the published Pages limits. No paid services, repository integration, access grants or deployments were authorized by this approval.

The owner can view the dashboard. Project-level maintainer access remains unverified because no project exists yet. Before the first preview, record the backup recovery contact privately and verify the release maintainer using their individual login. Limit any GitHub integration to this repository and request owner approval before granting access.

## Owner checklist

1. Sign in with an individual account. Select the company account and check Workers & Pages for an existing project by repository and project name. If found, verify its linked repository and production branch. If absent, confirm ownership and obtain approval before creating anything.
2. Record the accountable owner, backup recovery contact and release maintainer in the private team register. Confirm individual MFA and owner-controlled recovery. Keep recovery codes, identifiers and tokens out of tickets and logs.
3. Confirm the [Pages Free limits](https://developers.cloudflare.com/pages/platform/limits/) against expected preview volume. The published limits reviewed were 500 monthly builds, one build at a time, a 20-minute build timeout, 20,000 files per site and 25 MiB per asset. Verify the actual account plan separately. Pause for owner approval before any paid change.
4. Start with read access to inspect the project. Prefer an existing authorized release maintainer. Request only the permissions needed for the selected deployment path. Check [account roles](https://developers.cloudflare.com/fundamentals/manage-members/roles/) and document any broader scope before the owner grants access. Restrict any future Git integration to the intended repository. No billing, DNS or member administration is needed for this inspection.
5. Have the maintainer open the project and view deployment history using their own login. Record success or denial, date and role without screenshots containing private details. A successful read does not prove deployment rights. Verify those in the approved preview task.

## Handoff

Account existence, empty project list, Free plan suitability and release approver confirmed. Recovery backup and project-level maintainer access remain follow-up checks before the first preview. No access grant, repository connection or deployment was performed in this check.
