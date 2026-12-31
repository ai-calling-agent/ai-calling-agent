# 0003 — Separate browser voice from telephone dispatch

**Proposed.** Product, security and service owners should decide before any provider is connected.

## Context

A browser conversation is part of prototype acceptance. A campaign simulation must work without a carrier. A working microphone cannot establish that outbound calling is authorized.

## Proposal

Use separate browser voice, simulation and carrier adapters. Resolve the agent version and approved model on the server. Use an authenticated short-lived grant or server-negotiated WebRTC session as supported by the provider. Never expose a permanent key to the browser. Keep audio recording off.

Simulation produces deterministic, labelled events without provider access. The carrier path stays disabled until the business approves a specific route. Verify webhooks before writing business state. Require provider confirmation for a successful transfer.

## Alternative and test

One provider-specific controller could shorten the first integration but would couple session authorization to dialing. Validate separation by denying microphone access, ending a session twice, running simulation with network access blocked and checking that neither flow can create a live call. Record provider terms, voice quality and measured costs before acceptance.
