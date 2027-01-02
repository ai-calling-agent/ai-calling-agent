# CSV validation and import confirmation

Status: design for [issue #45](https://github.com/ai-calling-agent/ai-calling-agent/issues/45).
The scenarios below describe intended behavior for the single-client prototype.
Implementation belongs to #14 and #15. Consent and cross-team suppression scope
require the decisions tracked in #52. This design builds on the five-row example
in [First demonstration](prototype.md).

## Flow

1. An authenticated user with the import permission uploads a CSV for their team.
   The server creates a draft import and associates it with that team and actor.
2. The user maps a required phone column and optional name, email, company, and
   custom columns. The server rejects a missing phone mapping, ambiguous mappings,
   unsupported input, and a mapping to a nonexistent column.
3. A background validation job parses the rows, applies the selected mapping, and
   produces a preview. Upload and validation create no leads or call jobs.
4. The user reviews valid, duplicate, invalid, and suppressed rows, fixes the
   source or mapping if needed, and confirms a specific preview. A changed file
   or mapping invalidates that preview and requires validation again.
5. The server rechecks current permission and team scope, commits the accepted
   unique leads and import audit in one transaction, and returns the saved
   summary. Confirmation creates no campaign or call jobs.

The future interface should show progress, row-level errors, and a confirmation
summary. Its visual design will follow the supplied Google Stitch designs when
UI implementation begins.

## Validation and counts

Treat each uploaded row as one of three mutually exclusive validation results:
valid unique, duplicate, or invalid. A missing or malformed number is invalid.
Normalize valid numbers to E.164 before matching. An international number with
an explicit country code can be interpreted without a default region. A national
number requires an explicitly selected or otherwise approved region; if the
region is unavailable or the number cannot be interpreted, flag the row for
correction. Never silently guess a country.

Check duplicates after normalization within the file and against existing leads
in the user's team. The first valid occurrence is the candidate for a new lead;
later rows with that destination are duplicates. An existing lead is not silently
overwritten by a repeat import. Display that row as an existing duplicate and
preserve its prior history. Store sufficient import-row associations to report
which existing leads were encountered, subject to the agreed data model.

Suppression is a separate flag, not a fourth validation category. A suppressed
row may still be a valid unique lead and be stored for history, but it is not
eligible for calling. Report total rows, valid unique rows, duplicates, and
invalid rows so their sum reconciles. Report suppressed valid unique rows as a
subset. In the five-row demonstration the preview has two valid unique rows,
one duplicate, and two invalid rows. Of the two valid rows, one is suppressed
and one is eligible. Confirming the import creates two unique leads and zero
jobs. A repeat confirmation creates nothing further.

Preview counts are a snapshot. At confirmation, recheck team-scoped duplicates
and current suppression before writing. Show the final saved counts, including
any changed classifications caused by concurrent imports or suppression. A
preview is not proof of consent or permission to call.

## Confirmation and concurrency

Bind the confirmation to a server-issued import ID, team, file and mapping
revision, and idempotency key. Require a fresh authenticated request and current
import permission. Persist the import record, accepted leads, row associations,
counts, and audit event atomically. A retry with the same key and same confirmed
revision returns the stored result. Reusing a key for a different request must
fail with a conflict. Database uniqueness for the team and normalized phone,
plus transaction handling, resolves concurrent duplicate imports. If a
transaction fails, no partial confirmation is reported as successful.

Enforce scope in backend queries and database relationships. Do not expose other
teams' lead details or suppression reasons. The final suppression check belongs
immediately before every dispatch, including resume and retry. If eligibility or
suppression cannot be established, prevent dispatch. Immediate verbal opt-outs
must be recorded independently of import and remain effective on reimport.

## Data, access, and audit

Record the original filename, uploader, team, time, mapping revision, and row
counts. Keep phone number, optional fields, source, purpose, and consent evidence
only as needed for the approved workflow. Store custom fields as data, never as
instructions. Restrict access to previews and reject unauthorized cross-team
requests. Avoid contact data, raw CSV rows, credentials, and provider payloads in
diagnostic logs. Audit confirmation with actor, team, import ID, counts, time,
and result. Recording, transcript, and retention settings are outside this
design and follow #36 and #7.

The exact suppression scope across teams and the duration and deletion policy for
uploaded files, previews, and row associations remain open. Do not infer a
retention period or cross-team disclosure policy from the prototype fixture.
Define file size, row limits, supported encodings, and preview expiry during
implementation and make failures visible to the user.

## Verification examples

Use fictional data and no provider credentials. The following checks are
acceptance targets for #14 and #15, not claims about current application behavior.

| Scenario | Expected result |
| --- | --- |
| Five-row fixture in the demonstration | Two valid unique, one duplicate, two invalid, one suppressed; two leads and no jobs after confirmation. |
| Missing phone mapping or missing phone value | Mapping cannot be confirmed, or the affected row is invalid. |
| Equivalent formats for one number | Normalize to the same E.164 destination and flag the later row as a duplicate. |
| National number without a selected region | Flag the row for correction without guessing a country. |
| Two requests confirm the same preview | Both return the same stored outcome, with no duplicate leads or audit confirmation. |
| Two imports race for the same team and phone | At most one team lead exists; each completed summary reflects its actual commit. |
| Suppression arrives after preview | Confirmation reflects current suppression and a later dispatch is denied. |
| User loses permission before confirmation | The server denies the request without committing leads or jobs. |
| Cross-team import ID | Deny access without exposing another team's data. |
| Failure during confirmation | Roll back the import write and allow a safe retry using the same key. |

## Implementation dependencies

The current `main` branch has only an agent-profile table. [PR #86](https://github.com/ai-calling-agent/ai-calling-agent/pull/86)
proposes initial domain tables, including a team-scoped import key and lead phone
uniqueness. It does not yet define import-row associations, preview revisions,
or a durable confirmation response. Review and extend the accepted schema when
implementing #14. Authentication and permission checks depend on #6. This
document does not accept the proposed ADRs or authorize a live calling route.
