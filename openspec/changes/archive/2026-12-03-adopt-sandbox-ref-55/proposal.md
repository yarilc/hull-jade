# Proposal

## Why

`codex-container` currently pins `sandbox-ref-54` (`c712cd3`), where routine `--container-setup` walks users through the full questionnaire on every run, re-asks the provider or mirror acknowledgement every time, and prompts for Linux machine paths on Windows and macOS. Propagating `sandbox-ref-55` (`2239158`) brings the streamlined basic setup workflow, moves the full questionnaire to `--container-advanced-setup`, and persists per-mode acknowledgements in the protected installation.

## What Changes

- **Shared files and manifest.** Adopt the 9 modified shared files from `sandbox-container` tag `sandbox-ref-55` (`22391588aaca1e6d65092c23850324059a534f8a`) via `tools/propagate.py --apply`: `launcher/core.sh`, `launcher/macos/entry.py`, `launcher/macos/guest.py`, `launcher/windows/core.ps1`, `setup/launch.py`, `setup/setup.py`, `tests/test_macos_launcher.py`, `tests/test_setup.py`, and `tests/windows/shim_tests.ps1`. No shared files are added, removed, or unadopted. Move `tests/test_reference_copy.py` and the current-state references in `AGENTS.md`, `docs/setup.md`, and `docs/network-contract.md` to `sandbox-ref-55`.
- **BREAKING** Make `--container-setup` the short basic setup workflow. It selects Codex's `provider` mode (`openai-account` by default or a compatible saved method), enables Codex permission bypass (`CODEX_YOLO`), asks only for agent memory/CPU/process limits (`4g`, `2`, `512`) and optional host CA trust (`no`, default `/etc/ssl/certs/ca-certificates.crt`), resolves machine-local paths automatically, requires a verified same-host Unix Podman service (stopping with guidance if none is available), applies the displayed plan with artifact refresh without separate refresh/apply prompts, and skips the optional login prompt (reusing existing credentials or printing pending instructions).
- Add `--container-advanced-setup` across Linux, macOS, and Windows for the full configuration questionnaire, saved mode/budget/lifetime proposals, optional `podman.socket` activation or explicit unrestricted fallback when no service is reachable, separate refresh/apply prompts, and optional `codex login --device-auth`. Persist explicit `provider` and `mirror` acknowledgements independently under the protected installation root (`network-acknowledgements.json`) and share them between both setup commands. Windows `--container-install` invokes basic setup and keeps both setup commands available from the installed copy.
- **Documentation.** Re-render `README.md`, `docs/macos.md`, and `docs/windows.md` from `sandbox-ref-55` templates. Update Codex-owned `docs/setup.md` for basic vs advanced setup and persistent acknowledgements, update `agent/readme-notes.md` so its Windows sign-in note reflects basic vs advanced setup (then re-render `README.md`), and record verification in `docs/validation.md` and Codex's parity cell in `docs/network-contract.md`.
- **Codex-owned setup tests.** Adapt `tests/test_setup_wrapper.py` (route full-questionnaire PTY tests to `--container-advanced-setup`, cover both flags in standalone/help checks, and add basic PTY coverage for Codex provider/account/YOLO/short prompts, acknowledgement reuse across failed refresh, and missing-service refusal) and `tests/test_setup_runtime.py` (invoke `--container-advanced-setup` for full-questionnaire acceptance and answer provider/mirror acknowledgement only when not already recorded). Retain the identical-path native `TMPDIR` CA staging already present in `tests/test_runtime.py` (`fix-runtime-ca-staging-path`) and the existing Darwin dispatch in `codex-container.sh`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `container-setup`: Basic and advanced setup workflows, fixed basic resource and CA defaults, persistent per-mode network acknowledgements, verified-service requirement for basic setup, Codex YOLO enablement in basic setup, and automatic refresh/apply in basic setup.
- `macos-launcher`: Dispatch both `--container-setup` and `--container-advanced-setup` into the selected Apple Silicon Podman Machine guest, describe both in help, and install/update the managed Mac command after successful setup.
- `windows-launcher`: Dispatch both setup commands into the selected WSL distribution's systemd namespaces, identify machine paths in advanced setup, and list both in Windows help.
- `windows-installation`: Run basic setup during `--container-install` and keep both setup commands usable from `%LOCALAPPDATA%\Programs\codex-container`.

## Impact

**Changed:**
- 9 shared files (`launcher/`, `setup/`, `tests/`) and `tests/test_reference_copy.py`;
- rendered `README.md`, `docs/macos.md`, and `docs/windows.md`;
- Codex-owned `docs/setup.md`, `agent/readme-notes.md`, `AGENTS.md`, `docs/network-contract.md`, and `docs/validation.md`;
- Codex-owned `tests/test_setup_wrapper.py` and `tests/test_setup_runtime.py`;
- the four capability specifications listed above.

**Unchanged:**
- `codex-container.sh` (already carries the `sandbox-ref-54`/`sandbox-ref-55` Darwin dispatch) and `codex-container.ps1`;
- `Containerfile`, `.containerignore`, `agent/profile.json`, `agent/policies/default.json`, and `agent/launcher.sh`;
- `tests/test_runtime.py` (already sets `TMPDIR` to the native volume in `RuntimeTests.setUp`), `tests/run-runtime.sh`, `tests/test_network_runtime.py`, and `tests/test_wrapper.py`;
- `sandbox-container` and sibling wrappers (cross-repo parity sync stays follow-up after wrapper adoptions).
