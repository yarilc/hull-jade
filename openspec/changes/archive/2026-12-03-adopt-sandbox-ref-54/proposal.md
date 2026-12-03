# Proposal

## Why

Codex is on `sandbox-ref-38`. The operator picked `sandbox-ref-54` as the release the wrappers adopt, and Claude adopted it first as the pilot. Codex comes next, in the order the reference lists the wrappers. The tags since `sandbox-ref-38` bring:
- the macOS launcher;
- SELinux support for sessions, toolchains, the CA bundle and qualification;
- aarch64 qualification;
- templated user documentation;
- the removal of the bundled catalogs;
- the narrow adoption perimeter;
- the launcher's retry of a released container name.

## What Changes

- **Shared files.** `tools/propagate.py --apply` copies `sandbox-ref-54`:
  - 36 files modified, 3 added (`launcher/macos/entry.py`, `launcher/macos/guest.py`, `tests/test_macos_launcher.py`) and 12 removed (`setup/mirror-catalog/`, `setup/toolchain-catalog/`);
  - the `tests/test_reference_copy.py` manifest;
  - the current-state references in `AGENTS.md`, `docs/setup.md` and `docs/network-contract.md`.
- **The thin Bash entry.** `codex-container.sh` gains the reference's Darwin dispatch, so its text again matches the reference entry under Codex's name.
- **Templated documentation.**
  - `README.md` and `docs/{linux,macos,mirrors,security,toolchains,windows}.md` are rendered from the reference templates with Codex's profile. They replace the current 1556-line `README.md`.
  - Codex-specific content that the templates do not carry moves to a new `agent/readme-notes.md`, which the rendered `README.md` includes. Examples: Codex's own sandbox, the `openai-api-docs` profile with the documentation MCP host, device-code sign-in, `CODEX_YOLO`, and what to tell Codex about toolchains.
  - Generic details that only the old `README.md` held, and that the templates leave out, are not carried over. This follows the reference's simplification. Examples: the `chmod 700` migration, per-mount maxima, name collisions, the verification record format, the build context's relay exceptions.
- **Codex's documentation requirements.** Codex's own requirements that said "the README" now name the rendered file that holds each fact. They drop the generic details listed above, as the operator chose.
- **The narrow adoption perimeter** (`docs/propagation.md`, first adoption):
  - `tests/run-runtime.sh`: `--wrapper` runs `tests/test_wrapper.py` only, and the `--shared` mode and its module list go. The runner also finds the engine socket as the reference's does, so its modes run from a session.
  - `tests/test_network_runtime.py` keeps 9 cases:
    - Codex's 8 cases that `docs/launcher-test-map.md` does not assign to the reference: 5 agent-specific, `test_tls_destination_binding_controlled_profiles`, `test_guarded_arguments_stdin_status_and_tty_both_state_modes` and `test_leftover_delegation_opt_in_and_other_values`;
    - `test_provider_uses_real_proxy_and_cleans_resources`, which the shared `tests/test_guard.py` instantiates by name.

    It drops the other 18 cases, which the map assigns to the reference. Its installation copies the qualified shared code (`SHARED_CODE`) instead of a hand-written list and the removed catalogs.
  - `tests/test_runtime.py` gives each run's workspace a unique name, and `RuntimeTests` sets `TMPDIR` to its native volume. Its remapped-socket case also accepts the socket as a `unix://` URL.
  - `AGENTS.md` "Testing Guidelines" follows the checklist instead of rerunning the shared suites.
  - `tests/test_wrapper.py`: the qualification probe case builds the gate's scratch tree, which the `sandbox-ref-54` offline probe requires.
- **Review and parity.**
  - The plan's 17 review lines are checked.
  - Codex's parity cell moves to `sandbox-ref-54`. Copying the row to the other repositories waits for the end of the five adoptions.
- **Images in the session.** `localhost/codex-guard-toolchain:development` and `localhost/codex-cli:latest` are built in this session, so the checklist's runtime modes run here.

## Capabilities

### New Capabilities

- `macos-launcher`: the agent-neutral macOS launcher that `launcher/macos/` brings, with Codex's names.

### Modified Capabilities

Each takes the `sandbox-ref-54` text of the reference requirements changed since `sandbox-ref-38`, with Codex's names and Codex's own wording kept. Codex's spec layout differs from the reference's: the reference's `container-launcher` requirements live in Codex's `container-session`.
- `container-isolation`: SELinux launch inputs; the hardening, state and temporary-storage documentation in `docs/security.md`.
- `container-session`: the released-name retry; the leftover delegation refusal pointing to `docs/toolchains.md`; the session, first-run and endpoint documentation in the rendered files.
- `container-setup`: confined guard compilation and SELinux labels for wrapper-owned directories; mirror modules instead of a bundled catalog in mode-specific preparation.
- `dependency-mirror`: the operator-managed library and RPM signatures without bundled catalogs.
- `host-ca-trust`: the staged read-only bundle.
- `network-egress`: the architecture-bound guard identity, SELinux egress and offline qualification, proxy exit before readiness, and Apple Silicon in the platform and IPC requirements.
- `runtime-image`: the build documentation in `docs/linux.md`.
- `session-container-engine`: engine documentation in `docs/toolchains.md` and the engine's nested SELinux labeling.
- `shared-launcher`: the macOS launcher, the launch matrices, and the grouped and bounded launcher tests.
- `toolchain-library`: SELinux labels, archive downloads, operator recipes and documentation. The release catalog is removed.
- `workspace-mounts`: worktree documentation in `README.md` and `docs/security.md`.

## Impact

**Changed:**
- the shared files and the manifest;
- `codex-container.sh`;
- `README.md` and `docs/*.md` (rendered), and the new `agent/readme-notes.md`;
- `tests/run-runtime.sh`, `tests/test_network_runtime.py`, `tests/test_runtime.py` and `tests/test_wrapper.py`;
- `AGENTS.md`, `docs/setup.md`, `docs/network-contract.md`, `docs/validation.md`;
- the specs above.

**Unchanged:**
- Codex's image inputs, profile and policy;
- the reference and the other wrappers.

Host runs come with the release (`tools/adoption-run.sh` on WSL and Rocky 9), and so do Windows PowerShell 5.1 and an Apple Silicon session.
