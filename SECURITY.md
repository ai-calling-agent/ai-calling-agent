# Reporting security problems

[Report a vulnerability privately on GitHub](https://github.com/ai-calling-agent/ai-calling-agent/security/advisories/new).

Use this route for suspected credential leaks, unauthorized access, exposed contact data, unexpected calls, suppression failures or unsafe workflow permissions. Do not post security findings in public issues, discussions or pull requests.

Include the affected revision, expected and observed behavior, potential impact and minimal steps using synthetic data. Omit actual secrets, personal information, transcripts, recordings, access links and unredacted logs. Do not contact a real recipient to reproduce a problem.

The project is in initial setup. Report findings against the current main branch or an active PR and identify the revision. There are no supported production releases yet.

## Maintainer response

1. Acknowledge privately, assign a responder and preserve only the minimum evidence needed.
2. Contain any active exposure. Revoke or rotate exposed credentials immediately. Stop affected dispatch and provider sessions if applicable. Deleting a file alone cannot invalidate a leaked key.
3. Check affected revisions, logs and service activity. Keep incident evidence restricted. Escalate privacy or notification decisions to the responsible business owner.
4. Verify the fix with a synthetic regression case and independent review. Confirm containment before restoring service. Agree on disclosure timing before publishing details.
