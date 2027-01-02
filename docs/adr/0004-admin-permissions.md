# 0004 — Admin permissions and team boundaries

**Accepted on 2027-01-02.** [Decision history and product requirements](https://github.com/ai-calling-agent/ai-calling-agent/issues/29). Arham Nasir Khan approved separate creation and permission editing grants in planning chat. This document defines tests for #6. It grants no access.

## Decision context

Two roles support different teams without creating a new role for every combination of duties. A fixed Admin bundle would give every Admin the same powers. Individual grants require checks on every protected request, including exports and direct object access. An operator is a person performing a task, with no additional role.

## Action matrix

Super Admin access is global. Admin access requires an active account, a current grant for the action and a matching team. Deny missing permissions, missing team scope and unknown actions. Safety checks, consent, suppression and live-call approval apply to both roles.

| Action | Super Admin | Admin |
| --- | --- | --- |
| Create or promote a Super Admin | Allow an existing Super Admin | Always deny |
| Create a team Admin | Allow | Require accounts.create and own team |
| Change another Admin’s permissions | Allow | Require permissions.edit, same team and a subset of current grants |
| Escalate own rights or change team | Use separately authorized account management | Always deny |
| Delete an Admin | Allow with history preservation | Require deletion grant and own team. Deny any Super Admin target |
| View leads, import or edit leads | Allow | Check each action separately |
| View campaigns, edit, launch, pause, resume or cancel | Allow subject to safety checks | Require the specific grant for each operation |
| View or edit agents and run manual tests | Allow | Separate read, edit and test grants |
| Read reports, logs, summaries or transcripts | Allow subject to retention policy | Separate resource grants, own team only |
| Export data | Require permitted data scope | Require read and export grants for the requested data |
| Change transcript or recording preferences | Allow | Require the corresponding team setting grant |
| Manage global provider credentials or system policy | Allow | Deny by default pending explicit policy review |

## Account lifecycle

Bootstrap the first Super Admin through a restricted deployment command. Serialize the first grant, record its completion durably and reject repeated or concurrent execution. Disable public bootstrap. Multiple Super Admin accounts are allowed.

Use email and password for both roles. Optional MFA leaves unenrolled accounts exposed to password compromise. Require proof of enrollment before activation, challenge enrolled users and verify recovery independently. Both self-service and Super Admin initiated resets use expiring single-use email links. Reject replay, revoke prior sessions after reset and audit administrative resets. Never send passwords or log tokens.

Resolve the actor, target team and current grants on the server. Recheck them at mutation time and invalidate stale grants immediately. Reject the entire request if it grants anything outside the permitted subset. Record actor and target references, team, action, time, outcome and permission changes without secrets or conversation content.

On permanent account deletion, immediately deny login and active sessions, remove credentials and identifying profile fields, and preserve campaign attribution through a non-login actor reference. Retain only the minimum audit history under the approved retention policy.

## Acceptance scenarios for #6

1. Run concurrent bootstrap attempts against an empty installation. Exactly one succeeds. Create a second Super Admin through the first. Reject anonymous and Admin promotion requests.
2. Give one of two same-team Admins import permission. Only that Admin can import. Neither may export without an export grant.
3. Attempt a cross-team read, update, export and account deletion using known fictional IDs. Return no data and make no changes. Audit denials.
4. Create a teammate with a subset of current permissions. Reject a mixed allowed and forbidden grant, self-escalation and creation in another team.
5. Revoke a grant while a session is active. The next direct API action and attempt to delegate that grant must fail without another login.
6. Delete a fictional Admin. Reject their old session and login. Verify campaign history and minimal attribution survive.
7. Test both reset paths, expired and reused links, enrolled and unenrolled MFA, and failed recovery. Confirm audit records contain no credentials.
8. Give one Admin only accounts.create and another only permissions.edit. Verify the first can create a teammate with a permitted initial subset but cannot change an existing account, including one they created. Verify the second can change authorized grants but cannot create accounts. Repeat with both grants and neither. Reject an attempted update through duplicate creation. Verify denied writes preserve all existing grants.
9. Revoke permissions.edit in an active session. Deny subsequent edits while still allowing creation if accounts.create remains granted. Test the reverse independently.

## Independent delegation

Super Admin grants and revokes accounts.create and permissions.edit independently. A combined grant would let an account creator change existing access indefinitely. Creation can set an initial subset of the creator’s current grants only on a new same-team Admin. A duplicate request must never update an existing user. Editing another same-team Admin requires permissions.edit even if the actor created that account. Reject self-edits, changes to Super Admins, cross-team actions and changes outside the actor’s current authority. Preserve unrelated grants. Audit both operations and denials separately.
