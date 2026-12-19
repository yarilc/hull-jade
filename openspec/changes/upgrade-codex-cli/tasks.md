# Tasks

## 1. Upstream admission

- [ ] 1.1 Recheck Codex CLI under the family admission policy and record the result in `docs/validation.md`. Use the later of npm publication and GitHub release time. The 0.179.0 window opens at about 11:07 UTC on December 19. Read the notes after 0.173.0, including native artifact availability, and assess Codex sandbox changes against Hull's existing outer boundary. Verify that the entry contains the sources, timestamps, version or digest, and the decision. When the input is held, defer the pin change until a candidate is admitted.

## 2. Pin update and session verification

- [ ] 2.1 Update `CODEX_VERSION` in `Containerfile`. Bind the selected CLI, evidence and revision to `agent/policies/default.json` and refresh the wrapper's current notes, changelog and parity record. Inspect the pin and policy diff and verify that the expected version, source, applicable checksums and test bindings agree.
- [ ] 2.2 Run the wrapper's `test_image_pins`, `test_agent_profile`, `test_network_policy` and available `test_network_runtime` checks. Under the existing maintenance opt-in, record the CLI version, offline/startup and restricted checks, and any unavailable checks in the dated validation entry. Verify the wrapper's existing pinned-input procedure links to the family admission policy and that current policy metadata, evidence and notes agree with the selected CLI. Verify `git diff --check` and that the dated validation entry records the decision, previous and selected pin, supported checks, and reasons for any unavailable checks.

## Follow-up after closure

- On an authorized operator host, perform the maintenance rebuild and setup or qualification as applicable, and record authenticated and interactive behavior separately. Sync the wrapper-owned parity row using the family procedure.
