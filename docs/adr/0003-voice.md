# 0003 — Separate browser voice from telephone dispatch

**Accepted on 2027-01-02.** Arham Nasir Khan approved separate adapters for browser voice, offline simulation and future carrier dispatch. [Issue #33](https://github.com/ai-calling-agent/ai-calling-agent/issues/33) limits current tests to browser conversations and offline simulations. No phone calls are authorized.

## Boundaries

Both [prototype flows](../prototype.md) use the same immutable agent version. The server verifies team access and selects the adapter for each operation. Reject requests that attempt to change a saved mode or invoke carrier operations through browser or simulation routes. A spoken instruction, model response or failed connection cannot enable dialing.

| Mode | Allowed behavior | Required isolation |
| --- | --- | --- |
| Manual voice | Start a numberless browser WebRTC session after authorization. Release microphone tracks on failure or end. | No lead, telephone job, transfer or carrier credentials. |
| Simulation | Process fictional leads using deterministic local events and label every job, history entry and export SIMULATED. | No microphone, provider credentials or outbound provider requests. Never replay simulated jobs as live work. |
| Future telephony | Keep the carrier adapter disabled during current testing. | No fallback from other modes. Require separate approval and preflight before any future dispatch. |

A shared provider controller could reduce initial wiring but would couple voice sessions to dialing permissions. Separate adapters require distinct tests and configuration while allowing a voice provider change without redesigning campaign execution.

## Credentials and privacy

Keep permanent credentials on the server. Check current permissions, approved model, version and spending limits before issuing a short-lived session grant or negotiating WebRTC server-side. Reject expired grants and cross-team requests. Keep credentials and raw audio out of logs. Disable recording and full transcript storage for current tests.

## Acceptance tests

Use fictional data, fake transports and blocked external traffic in CI. Fail the test on any carrier invocation and assert zero live jobs and attempts after every scenario.

1. [Browser tests](https://github.com/ai-calling-agent/ai-calling-agent/issues/12) cover microphone denial, disconnect, mute and repeated End. Verify tracks stop and no phone number is required.
2. [Session authorization](https://github.com/ai-calling-agent/ai-calling-agent/issues/11) rejects expired or unauthorized requests. Verify the browser receives no permanent key. Try a forged live mode and a model-requested transfer. Both must fail before dispatch.
3. [Simulation](https://github.com/ai-calling-agent/ai-calling-agent/issues/19) runs twice with identical fictional inputs and no provider access. Compare outcomes, verify labels and check duplicate confirmation creates no extra job.
4. Simulate a voice provider outage. End the session safely. Confirm the failure never triggers a telephone fallback or a simulated success.

## Pending approvals

Compare OpenAI Realtime and ElevenLabs with the same browser scenarios under [#35](https://github.com/ai-calling-agent/ai-calling-agent/issues/35). Confirm account access, data handling and a spending cap under [#82](https://github.com/ai-calling-agent/ai-calling-agent/issues/82) before paid use. Only a witnessed two-way browser conversation counts as real voice evidence.

Defer carrier selection and integration testing until the client confirms its existing phone infrastructure. Any future live pilot requires [separate approval](https://github.com/ai-calling-agent/ai-calling-agent/issues/27), consent and suppression checks, verified provider events, monitoring and an emergency stop. Require provider confirmation before recording a successful transfer.
