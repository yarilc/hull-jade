# Proposal

## Why

`hull-jade` pins Codex CLI 0.173.0. Upstream has published newer Linux releases that can be taken once the admission and provider compatibility evidence is current.

## What Changes

- Move Codex CLI from `0.173.0` to 0.178.0, or 0.179.0 once admitted, subject to the update admission policy.
- Update `CODEX_VERSION` in `Containerfile`. Bind the selected CLI, evidence and revision to `agent/policies/default.json` and refresh the wrapper's current notes, changelog and parity record.
- Link the wrapper's existing pinned-input procedure to the family admission policy.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Existing requirements cover the maintenance change.

## Impact

- Affected repository — `hull-jade`. The wrapper owns its CLI inputs, provider policy and evidence. The existing narrower traffic policy covers the existing OpenAI API and account profiles. Upgrading the CLI also changes the build and qualification identity.
- On an authorized operator host, perform the maintenance rebuild and setup or qualification as applicable, and record authenticated and interactive behavior separately. Sync the wrapper-owned parity row using the family procedure.
