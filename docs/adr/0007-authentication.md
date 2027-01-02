# 0007 — Email login and application sessions

**Decision recorded on 2027-01-02.** Arham Nasir Khan selected the simpler browser-managed option. [Issue #34](https://github.com/ai-calling-agent/ai-calling-agent/issues/34) confirms Supabase Auth for email and password. FastAPI enforces [the two-role permission model](0004-admin-permissions.md). Public registration stays disabled.

## Identity and access

Supabase handles identity verification and credential lifecycle. This avoids maintaining a password database but requires provider availability, trusted callback URLs and recovery configuration. Keep service credentials in restricted server processes. Never embed them in browser builds, test fixtures or logs.

On every protected request FastAPI verifies the session and resolves the verified subject to an active application account. Check current role, grants and target team on the server. Reject unknown, expired or revoked sessions and fail closed if access state cannot be established. Ignore client-supplied role or team claims. Recheck authorization before committing a mutation. Account creation and editing an existing account's permissions remain independent.

## Browser-managed sessions

Use the Supabase JavaScript client in React for email login, token refresh and sign-out. Send the access token as a bearer token only to the configured FastAPI origin over HTTPS outside local development. Keep refresh tokens within the SDK. Do not copy tokens into URLs, logs or custom storage. Browser scripts can access the session, so avoid untrusted scripts and unsafe HTML rendering.

Use one shared FastAPI authentication dependency. Validate signature, expected issuer, audience and expiry with a supported library. Check the verified session ID and subject against current Supabase session state when looking up the active account. Use a restricted server-side lookup that returns only the required result. Deny missing sessions and enforce configured expiry independently. See [Supabase session guidance](https://supabase.com/docs/guides/auth/sessions).

On sign-out clear protected UI state and sign out the current session through the SDK. Report a failed remote logout and offer retry. A previously issued token can still pass signature checks until expiry, so reject it when its session is gone. Require fresh login if refresh fails. This reuses Supabase session state without an additional cookie service or Redis session store.

## Recovery and enrollment

- Return a generic response to self-service reset requests. Rate-limit requests. For a Super Admin initiated reset, check current authority and record the actor and target. Send the single-use expiring link to the verified address through an allowlisted callback. Never disclose it to the initiator.
- Restrict recovery sessions to password change. Reject expired or reused links. Revoke existing sessions after reset and require fresh login. A password reset cannot remove an enrolled second factor.
- Both roles may opt into MFA. Verify enrollment before activation and require the challenge on subsequent logins. Require independent identity verification for lost-factor recovery. Deny recovery when proof is insufficient. Audit enrollment, recovery, resets and denials using minimal references without secrets.
- Bootstrap the first Super Admin through a restricted deployment command with a durable one-time guard. Serialize concurrent runs. Reject subsequent attempts even after deletion. Audit the initial grant. Further promotions require an existing Super Admin.

## Verification plan

Use fictional users across two teams, local captured mail and no external delivery. These scenarios remain unexecuted.

| Test | Expected result |
| --- | --- |
| Anonymous request, expired session, invalid identity or replay after logout | Deny access without data or changes. |
| Replay an unexpired access token after successful sign-out or interrupt the session lookup | Reject the request even when the signature is valid. |
| Revoke a grant during an active session, then repeat the API request | Deny immediately without requiring logout. |
| Change a target ID to another team or submit an elevated role | Deny the read or mutation and audit the attempt. |
| Run each reset flow with valid, expired and replayed links | Only first valid use succeeds. Old sessions fail. |
| Exercise both roles with and without MFA, then attempt recovery without proof | Enrolled accounts require a challenge. Unverified recovery fails. |
| Race two bootstrap commands and try public signup | Exactly one initial grant. No public account creation. |

Coordinate local verification with [#69](https://github.com/ai-calling-agent/ai-calling-agent/issues/69), API enforcement with [#6](https://github.com/ai-calling-agent/ai-calling-agent/issues/6), staging callbacks with [#72](https://github.com/ai-calling-agent/ai-calling-agent/issues/72) and bootstrap with [#73](https://github.com/ai-calling-agent/ai-calling-agent/issues/73).
