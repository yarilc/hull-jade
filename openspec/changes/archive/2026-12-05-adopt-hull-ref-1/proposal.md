# Proposal

## Why

The workspace change `rename-to-hull` renames the launcher family to hull, and `hull-core` released the renamed shared components as `hull-ref-1`. This wrapper, which runs Codex CLI, becomes `hull-jade`. It adopts that release and renames its own identity in the same change.

## What Changes

- Adopt `hull-ref-1` from `sandbox-ref-58` through `tools/propagate.py`: the shared files, the manifest (`hull-ref-1`, sibling `hull-core`), the rendered README and guides, and the parity cells.
- **BREAKING** Rename the wrapper's own identity:
  - entry scripts `hull-jade.sh` and `hull-jade.ps1`, command `hull-jade`;
  - prefix `HULL_JADE`, labels `io.hull-jade`;
  - images `localhost/hull-jade`, `-egress`, `-guard-toolchain` and `-engine`, and state `hull-jade-egress`;
  - session home `/hull-home`;
  - approval bypass `HULL_JADE_YOLO`, which replaces `CODEX_YOLO`;
  - `identifiers` lead with `hull-jade` and `hull_jade`.
- Declare the harness (`Codex CLI`, vendor `OpenAI`) in the profile. The README renders the product title and the non-affiliation notice from it.
- Keep the Codex CLI names that working with the harness requires: the `codex` command, `CODEX_HOME`, `.codex`, `CODEX_*` and `OPENAI_*` variables, and the policy profiles and hosts.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

The renamed names in 114 requirements of these capabilities: `container-isolation`, `container-session`, `container-setup`, `dependency-mirror`, `host-ca-trust`, `macos-launcher`, `network-egress`, `runtime-image`, `session-container-engine`, `shared-launcher`, `toolchain-library`, `windows-installation`, `windows-launcher`, `workspace-mounts`.

## Impact

Profile, agent launcher part, entry scripts, `Containerfile`, docs, `AGENTS.md`, per-wrapper tests and specs. Existing installations, images and state under the old name stay untouched; the operator sets up `hull-jade` afresh.
