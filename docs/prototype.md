# First demonstration

The following are proposed acceptance scenarios. They describe planned behavior. None is an assertion about a running service.

## Start with one agent version

An authorized administrator saves an immutable version containing the approved business identity, language, voice, opening disclosure and FAQs. An operator selects that version for both flows. Editing the profile later must leave prior sessions and campaigns tied to their original version.

## Manual voice test

1. Without a CSV or phone number, open Manual Test. Check that the browser has not requested microphone access.
2. Press Start, deny access and verify recovery instructions. Retry, allow the microphone and exchange two spoken turns with an approved AI service. Verify that the agent identifies itself as AI.
3. Ask a question outside the FAQs. Expect an uncertainty response and an offer of human follow-up. A request for a person creates a pending handoff, never a false transfer confirmation.
4. Mute, resume and end. Verify that tracks stop, a second End is harmless and no telephone job or carrier cost exists. Check the version and duration in the session history.

Real voice requires approved provider access and a spending limit. Without it, mark the conversation test blocked. Keep recording off and transcript storage off until approved.

## Campaign simulation

Use a fictional five-row batch. Include one eligible lead, a duplicate of that lead, one invalid number, one missing number and a valid but suppressed lead. Use only reserved test destinations with outbound access disabled.

| Stage | Expected result |
| --- | --- |
| Map and preview | Five rows = two valid unique leads + one duplicate + two invalid rows. One valid lead is suppressed. |
| Confirm import twice | Two unique leads, one eligible, zero jobs. A repeated request adds nothing. |
| Confirm simulation twice | One job for the eligible lead. The selected version and SIMULATED label remain visible. |
| Pause and resume | No new dispatch while paused. Recheck suppression before resuming. |
| Cancel a waiting job in a fresh run | Pending work is cancelled. A retry cannot revive the campaign. |
| Inspect history | Manual sessions stay separate. Simulated attempts have no provider charges. |

On a fresh fixture, simulate a verbal opt-out before a retry. Reimport the destination and confirm suppression still blocks all later attempts in that scope. A numberless manual roleplay must never create a real phone suppression entry.

## Before considering live calls

Keep real destinations and carrier credentials outside this demonstration. A separate pilot decision must address consent evidence, jurisdiction, calling windows, caller ID, provider verification, opt-out handling, staffing, maximum spend, monitoring and emergency stop. A CSV is not evidence of permission to call. No model output may independently authorize dialing or transfer.
