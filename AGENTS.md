# Instructions for coding assistants

## Start with the requested change

- Read the task, [README](README.md), [contributor guide](CONTRIBUTING.md), relevant [decisions](docs/adr/README.md) and neighboring files. Treat proposed choices as proposals.
- Check the active branch and local changes. Work on one topic branch. Preserve other contributors' changes. Do not push to main or rewrite shared history.
- Follow the user's authorized scope. Do not invite people, create tickets, publish changes, merge, deploy, change access or incur costs without explicit approval.

## Keep the prototype safe

- Use only fictional inputs. Keep credentials, contact lists, recordings, transcripts and raw provider payloads out of the repository, prompts, screenshots and logs.
- Keep manual voice, simulation and live telephony separate. Never make an external call from a fixture or CI job. Label all synthetic results and never present simulated voice as a real provider test.
- Enforce authorization, confirmation and suppression on the server. Never execute model-suggested privileged actions without policy checks. Stop and flag any request to silently bypass safeguards.
- Prefer scoped changes and existing libraries. Explain new providers, data collection, permissions, runtime dependencies or recurring costs before introducing them.

## Verify and hand off

Run the applicable checks in [CONTRIBUTING.md](CONTRIBUTING.md). Check changed links, templates, examples and negative paths. Never remove a required check to turn a failure green. Report changed files, checks actually run, failures, limitations and any human decision still needed. Keep security reports private using [SECURITY.md](SECURITY.md).
