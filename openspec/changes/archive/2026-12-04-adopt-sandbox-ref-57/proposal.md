# Proposal

## Why

`codex-container` currently pins `sandbox-ref-55`, while `sandbox-container` has published `sandbox-ref-57` (`f09d90b3e4d3a397a811429db69a77bbf476b805`). Adopting `sandbox-ref-57` in one step brings Codex onto the wrapper-managed dedicated `sandboxes` Podman Machine, host-backed sandbox data persistence and recovery, noninteractive machine startup, automatic restricted qualification during managed bootstrap, and SELinux-safe CA bundle staging in the qualification probe.

## What Changes

- Adopt the 24 modified and 2 added shared files (`launcher/macos/machine.py`, `launcher/windows/machine.ps1`) from `sandbox-container` tag `sandbox-ref-57` via `tools/propagate.py`, update `tests/test_reference_copy.py` to pin `f09d90b3e4d3a397a811429db69a77bbf476b805`, and regenerate `README.md` and the six user guides from the tagged templates.
- **BREAKING**: Switch the default desktop Podman Machine on macOS (`libkrun`) and Windows (`wsl`) from `podman-machine-default` to the shared dedicated `sandboxes` machine managed across wrappers, requiring `podman.exe` alongside `wsl.exe` on Windows, refusing launches while another Podman Machine is running, coordinating auto-start/auto-stop via OS session locks, and running host Podman Machine commands with detached stdin.
- **BREAKING**: Persist desktop Codex configuration (`<host_root>/codex-container/config`), isolated state (`<host_root>/codex-container/state`), portable wrapper preferences (`preferences.json`), shared mirror profiles (`shared/mirrors/`), and saved toolchain recipes (`shared/toolchains/`) under `${HOME}/.config/sandboxes/` (macOS `virtiofs` POSIX `0700`; Windows NTFS-ACL-verified `drvfs`), with machine-recovery seeding and `--container-toolchain restore`.
- Run the fixed qualification gate automatically during managed restricted launches when boot, engine, code, profile, policy, or effective budget/hardening inputs change, while keeping direct manual launches gated on explicit qualification and keeping `--container-qualify` available.
- Stage a private `0400` labeled copy of the selected host CA bundle for the confined qualification identity probe on SELinux engines so host CA import passes qualification without permission errors, binding the measured bytes to the report and removing the temporary stage afterwards.
- Update Codex-owned documentation (`AGENTS.md`, `agent/readme-notes.md`, `docs/setup.md`, `docs/network-contract.md`, `docs/validation.md`) and Codex-owned setup/runtime acceptance tests (`tests/test_setup_wrapper.py`, `tests/test_setup_runtime.py`) to describe and verify the new desktop layout, host CA handoff, portable preferences recovery, managed bootstrap qualification across `openai-account` and `openai-api`, and SELinux CA staging.

## Capabilities

### New Capabilities

### Modified Capabilities

- `container-isolation`: Persist default shared Codex configuration and isolated state under the verified host sandbox root on desktop Podman Machines, admit Windows host-NTFS-ACL-verified `drvfs` state strictly inside that root, and support read-only host-backed state.
- `container-session`: Run the fixed qualification gate during eligible managed restricted bootstrap when boot, code, profile, policy, or effective hardening/budget inputs lack matching evidence, while keeping manual launches gated on explicit qualification.
- `container-setup`: Allow user-scoped dedicated Podman Machine provisioning, apply host-captured desktop CA trust without re-prompting, persist portable `preferences.json` for machine recovery, protect host sandbox control/sibling paths from state mounts, offer post-setup saved toolchain restoration, and qualify effective managed launch budget overrides.
- `dependency-mirror`: Store operator-managed mirror profiles under `<host_root>/shared/mirrors` on macOS and Windows Podman Machines so profiles survive machine recreation across wrappers.
- `host-ca-trust`: Stage a private read-only labeled copy of the selected CA bundle for the confined qualification identity probe on SELinux engines, hash the read bytes, and clean up the stage on success or failure.
- `macos-launcher`: Provision and manage the dedicated `sandboxes` machine (`libkrun`, 4 CPUs, 8 GiB RAM, 100 GiB disk, `/Users` and `/Volumes`), coordinate noninteractive auto-start/auto-stop via OS session locks, hand off verified `~/.config/sandboxes` over `virtiofs`, qualify fresh guest boots within the machine lease, and update macOS guidance.
- `network-egress`: Require new evidence through the fixed gate during managed restricted launches when boot, profile, or policy changes, while keeping manual launches gated on explicit qualification.
- `session-container-engine`: Require the managed bootstrap to run the fixed gate including engine containment when an installation's qualification lacks eligible engine checks.
- `toolchain-library`: Save normalized schema-2 recipe snapshots under `<host_root>/shared/toolchains/` on `add`, remove them on `remove`, support `--container-toolchain restore [<name>]` in topological dependency order, and document the host recipe store alongside guest binary/image storage.
- `windows-installation`: Initialize and start the dedicated `sandboxes` machine during `--container-install`, verify `podman.exe` and no conflicting machine before copying, reuse host-captured CA selection, stop the machine on exit when idle, and keep `--container-uninstall` side-effect-free on the machine.
- `windows-launcher`: Target the dedicated `sandboxes` machine via `podman.exe` with dynamic WSL distro/user discovery, coordinate noninteractive auto-start/auto-stop via OS locks, verify strict NTFS ACLs and non-reparse-point safety on `%USERPROFILE%\.config\sandboxes`, forward trusted host sandbox markers and `CODEX_CONTAINER_WINDOWS_MACHINE` help/filtering, protect control/sibling paths, and qualify fresh WSL boots within the machine lease.

## Impact

- **Shared files (copied unchanged from `sandbox-container` `sandbox-ref-57`)**: 24 modified files under `launcher/`, `network/`, `setup/`, and `tests/`, plus 2 added files (`launcher/macos/machine.py`, `launcher/windows/machine.ps1`); thin entries `codex-container.sh` and `codex-container.ps1` already match `sandbox-ref-57`.
- **Codex-owned docs and manifest**: `tests/test_reference_copy.py`, `AGENTS.md`, `agent/readme-notes.md`, `docs/setup.md`, `docs/network-contract.md`, `docs/validation.md`, plus regenerated `README.md` and `docs/{linux,macos,mirrors,security,toolchains,windows}.md`.
- **Codex-owned tests**: `tests/test_setup_wrapper.py` and `tests/test_setup_runtime.py` (with `tests/test_network_runtime.py` verified against the updated `SHARED_CODE` inventory).
- **Compatibility**: Native Linux behavior, `Containerfile` pins (`CODEX_VERSION=0.169.0`, `OPENSPEC_VERSION=2.0.0`), `agent/profile.json`, and `agent/policies/default.json` remain unchanged; no silent credential migration occurs from legacy guest-local `~/.codex` directories, and updated protected installations require setup refresh to adopt the new code identity.
