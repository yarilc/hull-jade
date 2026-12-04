# Design

## Context

`codex-container` currently pins `sandbox-container` tag `sandbox-ref-55` (`22391588aaca1e6d65092c23850324059a534f8a`). See `proposal.md` for motivation.

A read-only propagation dry run from `sandbox-ref-55` to `sandbox-ref-57` (`f09d90b3e4d3a397a811429db69a77bbf476b805`) verified the following baseline facts in this workspace:

- **Shared copy scope**: 24 modified shared files under `launcher/`, `network/`, `setup/`, and `tests/`, plus 2 added files (`launcher/macos/machine.py`, `launcher/windows/machine.ps1`), 0 removed, 0 unadopted, and 7 rendered guides (`README.md`, `docs/{linux,macos,mirrors,security,toolchains,windows}.md`).
- **Thin entries**: `codex-container.sh` and `codex-container.ps1` are already byte-identical to `sandbox-container.sh` and `sandbox-container.ps1` at `sandbox-ref-57` (Darwin dispatch and shared Windows shim invocation are already present).
- **Codex profile**: `agent/profile.json` sets `config_home: ".codex"`, `shared_dirs: []`, `approval_bypass_env: "CODEX_YOLO"`, and two provider methods (`account` -> `openai-account` with `login --device-auth`; `api` -> `openai-api` with `OPENAI_API_KEY`), plus optional `openai-api-docs` in `agent/policies/default.json`.
- **Propagation review lines**: `AGENTS.md` (lines 14–21), `docs/setup.md` (lines 599, 616), `codex-container.ps1:2`, `codex-container.sh:10`, and `tests/test_network_runtime.py:62`.
- **Checklist map**: `tools/test-areas.json` SHA-256 `f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b`, selecting host unit checks (`test_reference_copy`, `test_alignment`, `test_agent_profile`) and the five wrapper runtime modes (`--setup-runtime`, `--qualification`, `--wrapper`, default, `--network`).

## Goals / Non-Goals

**Goals:**

- Deliver one traceable, byte-identical adoption of `sandbox-ref-57` covering all five archived reference changes (`manage-dedicated-podman-machine`, `persist-sandbox-data-on-host`, `qualify-during-managed-bootstrap`, `avoid-interactive-podman-machine-start`, `fix-selinux-qualification-ca`).
- Keep Codex's existing OpenSpec capability boundaries, `Containerfile` pins (`CODEX_VERSION=0.169.0`, `OPENSPEC_VERSION=2.0.0`), `agent/profile.json`, and `agent/policies/default.json` intact.
- Align Codex-owned documentation and setup/runtime acceptance tests with the adopted behavior.

**Non-Goals:**

- Editing shared files inside `codex-container` or introducing Codex identifiers into shared modules.
- Updating `Containerfile` versions/base digests or OpenAI provider policy inventories.
- Implementing automatic credential migration from legacy guest-local `~/.codex` into `~/.config/sandboxes/codex-container/config`.
- Editing sibling repositories' `docs/network-contract.md` parity tables during this change (handled in the cross-repository parity workflow after wrapper adoptions close).

## Decisions

### D1. Adopt `sandbox-ref-55 -> sandbox-ref-57` directly in one propagation run

Run `python3 -I tools/propagate.py ../codex-container sandbox-ref-55 sandbox-ref-57` (dry run, then `--apply`) from `../sandbox-container`.

- **Rationale**: `sandbox-ref-57` adds only the SELinux CA staging fix (`network/qualification_records.py`, `tests/test_qualification.py`) on top of `sandbox-ref-56`. Skipping a separate `adopt-sandbox-ref-56` branch avoids publishing an intermediate release with the known SELinux CA qualification bug and avoids duplicate manifest/validation churn.
- **Clean-tree handling**: Because `--apply` refuses a dirty target tree, temporarily stage `openspec/changes/adopt-sandbox-ref-57/` outside the checkout for the duration of `--apply`, then restore it on `adopt-sandbox-ref-57` on both success and failure.
- **Review-line disposition**:
  - `codex-container.sh:10` and `codex-container.ps1:2` already match `sandbox-ref-57` byte for byte; confirm via `tests.test_alignment` and `tests.test_reference_copy`.
  - `tests/test_network_runtime.py:62` already builds `installation_files()` dynamically from `records.SHARED_CODE` (`launcher/macos/machine.py` and `launcher/windows/machine.ps1` are host-side helpers outside `SHARED_CODE`); verify with `tests.test_network_runtime.NetworkRuntimeInstallation`.
  - `AGENTS.md` and `docs/setup.md` review lines require targeted doc updates (D3).
- **Alternative considered**: Two sequential adoptions (`ref-55 -> ref-56`, then `ref-56 -> ref-57`). Rejected because `propagate.py` already supports the combined jump cleanly with zero conflicts and `sandbox-ref-57` is the active release tag.

### D2. Preserve Codex's existing capability topology for spec deltas

Map the reference changes' `[not in target]` capabilities into Codex's established main specs instead of creating duplicate capability folders:

- Reference `persistent-state` -> Codex `container-isolation` (`Private persistent state directory`, `Explicit isolated application home`, `Isolated home privacy`, `Read-only state`).
- Reference `container-launcher` -> Codex `container-session` (`Restricted launches require current local qualification`, `Qualification binds agent hardening settings`).
- Reference `network-egress` (`Profile-bound restricted identity`) -> Codex `network-egress` (`Credential-free local enforcement qualification` and `Single protected agent profile`), plus Codex `session-container-engine` (`Engine containment is qualified`) so engine qualification aligns with managed bootstrap.
- All other capabilities (`container-setup`, `dependency-mirror`, `host-ca-trust`, `macos-launcher`, `toolchain-library`, `windows-installation`, `windows-launcher`) map 1:1.

- **Rationale**: Keeps `openspec/specs/` consistent with Codex's prior adoptions and prevents overlapping ownership of state and qualification requirements.

### D3. Update Codex-owned documentation sources and re-render guides against `sandbox-ref-57`

Update the four Codex-owned documentation files before verifying rendered output:

- `AGENTS.md`: Document `launcher/macos/machine.py` and `launcher/windows/machine.ps1`, the dedicated `sandboxes` Podman Machine, `~/.config/sandboxes/` host persistence, managed bootstrap qualification, and SELinux CA staging, alongside the propagated `sandbox-ref-57` pin.
- `agent/readme-notes.md`: Update the desktop credential/state notes to reflect that Windows and macOS Codex state defaults to host-backed `%USERPROFILE%\.config\sandboxes\codex-container\config` / `~/.config/sandboxes/codex-container/config` (still separate from native Codex `~/.codex`) rather than staying guest-only.
- `docs/setup.md`: Replace outdated `podman-machine-default` / manual `podman machine start` descriptions in the Windows section with dedicated `sandboxes` machine management, `podman.exe` checks, host NTFS ACL verification on `%USERPROFILE%\.config\sandboxes`, host CA pre-setup handoff, portable `preferences.json` recovery, post-setup toolchain restore, managed bootstrap qualification, SELinux CA staging, and updated requirement-coverage entries.
- `docs/network-contract.md`: Keep `--apply`'s updates to Codex's and the reference's Contract adoption cells, copy the current reference row from `sandbox-container`, and append Codex's `sandbox-ref-57` session results to Codex's Real enforcement cell while preserving historical tags and other wrappers' rows verbatim.

After editing `agent/readme-notes.md`, run `python3 -I ../sandbox-container/tools/render_docs.py --target . --tag sandbox-ref-57` and verify with `--check`.

### D4. Adapt Codex-owned setup and runtime acceptance tests and follow batched validation

- **`tests/test_setup_wrapper.py`**: Keep existing basic/advanced PTY tests and add Codex-specific synthetic coverage for:
  - portable host `preferences.json` seeding (e.g., saved `api` / `openai-api`, `worktree`, `isolated` state under `<host_root>/codex-container/state`, `run_timeout`) combined with host-captured desktop CA trust handoff (verifying no duplicate `Trust a host CA bundle?` or `CA bundle file` prompt, `ca_bundle` excluded from `preferences.json`, and active release + `preferences.json` preserved on candidate smoke failure).
- **`tests/test_setup_runtime.py`**: Extend `SetupRuntime` (mirroring the `sandbox-ref-56` wrapper acceptance pattern) with a `check_managed_api_bootstrap` helper exercised from `test_fresh_provider_new_terminal_rerun_offline_and_failed_update`:
  - add a test-only `CODEX_TEST_REJECT_QUALIFICATION=1` hook to the disposable `podman` shim rejecting `codex-container-qualification-*` network creation;
  - switch to `CODEX_CONTAINER_NETWORK_PROFILE=openai-api` after `openai-account` setup (`ca=True` already exercises the host CA path), verify failed bootstrap qualification blocks Codex startup (`status=qualification-required`, no stdout marker, report directory unchanged), then verify automatic bootstrap qualification succeeds while preserving piped stdin and reuses the report on repeat when `reusable` is true.
- **Validation strategy**: Follow `AGENTS.md` and `docs/propagation.md` — run host unit tests (`test_reference_copy`, `test_alignment`, `test_agent_profile`, `test_setup_wrapper`, `test_network_runtime.NetworkRuntimeInstallation`) with private `SANDBOX_TEST_TMPDIR` / `SANDBOX_TEST_STATE_ROOT`, static checks (`bash -n`, Python 3.9 compile on Rocky 9 if available, `git diff --check`, `openspec validate adopt-sandbox-ref-57 --strict`, `render_docs.py --check`), `shellcheck.sh` / `powershell.sh` if available, and the five checklist runner modes (`--setup-runtime`, `--qualification`, `--wrapper`, default, `--network`) when images and engine allow. Run independent checks in parallel and serialize engine-sharing checks. Cite `sandbox-container`'s `sandbox-ref-57` validation record as evidence for shared fixture-only suites and record unavailable checks with exact reasons in `docs/validation.md`.

## Risks / Trade-offs

- **New qualification code identity invalidates existing `sandbox-ref-55` releases** -> Mitigation: Operators refresh with `--container-setup` (or Windows `--container-install`); setup validates the candidate release before switching `current` and retains the previous release on failure.
- **Breaking desktop machine/state defaults (`sandboxes` machine and `~/.config/sandboxes/`)** -> Mitigation: No silent credential migration is performed; existing `CODEX_CONTAINER_MACOS_MACHINE` / `CODEX_CONTAINER_WINDOWS_MACHINE` overrides remain documented, and operators sign in cleanly (`codex-container login --device-auth` or `OPENAI_API_KEY`) into the new host-backed `~/.config/sandboxes/codex-container/config`.
- **Working-session environment constraints (missing `localhost/codex-cli:latest` or guard toolchain images, no Apple Silicon or Windows host, workspace `AF_UNIX` restrictions)** -> Mitigation: Use private native/workspace test temp storage, exercise simulated qualification and setup wrapper checks in the working session, record unavailable checks explicitly in `docs/validation.md`, and track host verification (`adoption-run.sh`, Apple Silicon `libkrun` + CA import smoke, Windows PowerShell 5.1/7 + `windows-validate.ps1`) as post-closure follow-up.
- **Rendered README length** -> Mitigation: Keep edits in `agent/readme-notes.md` concise and avoid expanding rendered `README.md` further; note that tightening existing wrapper README notes below the 160-line template test threshold is tracked separately if needed.

## Migration Plan

1. After applying and merging `adopt-sandbox-ref-57`, operators on Linux/macOS run `./codex-container.sh --container-setup` (stopping `podman-machine-default` first on macOS/Windows if running); Windows operators run `.\codex-container.ps1 --container-install`.
2. On desktop hosts migrating from `podman-machine-default`, sign in once into the new host-backed Codex configuration (`codex-container login --device-auth` or `$env:OPENAI_API_KEY` / `OPENAI_API_KEY`); subsequent machine recreations preserve configuration, `preferences.json`, mirror profiles, and saved toolchain recipes under `~/.config/sandboxes/`.
3. Rollback before activation is automatic in `setup.py`; rollback of the repository change before merge is discarding the `adopt-sandbox-ref-57` branch (`git switch main && git branch -D adopt-sandbox-ref-57`).
