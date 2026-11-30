# Proposal

## Why

Codex runs on `sandbox-ref-36` (`ce2c9d2`). The reference is at `sandbox-ref-37` (`be37568`). The tag brings the read-only dependency mirror:
- `mirror` mode, and `/mirror/` routes beside CONNECT in `provider` mode;
- `--container-mirror` and its `rocky9` and `al2023` catalog;
- multiplex protocol v2 (`MUX_PROTOCOL = 2`, guard revision `abi3-seccomp-mux-v2`);
- self-contained build contexts;
- Windows drive profile imports;
- host Python 3.9 support for `--container-mirror verify`.

The reference validated the tag on native Rocky Linux 9, WSL and a Windows Podman machine. Claude is adopting it in its own change. Until Codex adopts it, Codex has no mirror, and the next tag would have to cross the same gap.

## What Changes

- **Adopt the tag with `tools/propagate.py`, from `sandbox-ref-36`.** The 2026-11-30 dry run gave this plan:
  - update 33 shared files under `launcher/`, `network/`, `setup/` and `tests/`;
  - add 10:
    - the five `network/mirror*.py` modules;
    - `setup/mirrors.py` and the `setup/mirror-catalog/` recipes `al2023.json` and `rocky9.json`;
    - `tests/test_dependency_mirror.py` and `tests/test_mirror_profiles.py`;
  - remove none; nothing is "not adopted";
  - rewrite 2 references in `README.md` and one each in `AGENTS.md` and `docs/setup.md`;
  - rewrite 4 references in `docs/network-contract.md` and keep 12 as history;
  - move the manifest to commit `be3756828e78aef03770ad8ad9d273051bfe2311`;
  - list 63 `review:` lines of Codex's own files.

  `codex-container.ps1` and `.gitattributes` already match the tag.
- **Codex's build context.** `network/mux.py` and `network/relay.py` now import `network/revisions.py`, so:
  - the `Containerfile` copies it to `/opt/sandbox-egress/` beside them;
  - `.containerignore` admits it.
- **Codex's own tests, aligned with the tag:**
  - `tests/test_image_pins.py`:
    - the relay-input checks name `network/revisions.py`;
    - it takes the reference's `BuildContextTests`, which check every shipped build context against its allowlist and the local imports of the copied modules;
  - `tests/test_runtime.py`: the build-context allowlist case includes `network/revisions.py`;
  - `tests/test_network_runtime.py`:
    - the fixture installation copies `setup/mirrors.py` and `setup/mirror-catalog/`;
    - the protocol readiness case mutates `mux=2` into `mux=1`. Today it replaces ` mux=1`, which no longer occurs, so the case would pass without testing anything;
  - `tests/test_setup_runtime.py`:
    - it expects `enforced revision=abi3-seccomp-mux-v2`;
    - its historical-proxy mutation matches the new readiness line of `network/proxy.py`, and checks that the source actually changed;
    - `answers()` follows the questionnaire for `mirror`;
  - `tests/test_setup_wrapper.py`:
    - `answers()` follows the questionnaire for `mirror`;
    - the saved-modes case adds a saved `mirror` mode;
    - the invalid-mode message is `must be offline, mirror, provider, or unrestricted`;
  - `tests/run-runtime.sh`: the fixed `--shared` list gains `test_dependency_mirror` and `test_mirror_profiles`, the two shared modules the tag adds.
- **Codex's documentation:**
  - `README.md`, `docs/setup.md` and `AGENTS.md` describe:
    - `mirror` mode and `/mirror/` in `provider` mode;
    - `--container-mirror` with its catalog, profiles and Windows drive paths;
    - `.sandbox-mirrors.json` and the client settings;
    - the request-visibility notice;
    - the image refresh needed by the protocol and guard revisions;
    - the three relay inputs;
    - the two new shared tests;
  - `docs/network-contract.md` gains the dependency mirror section and updates the parity table.
  - Codex's `provider` default, the OpenAI profiles and `CODEX_YOLO` do not change.
- **Validation in the working session**, as `AGENTS.md` requires:
  - the manifest and alignment tests;
  - the unit suites on the host and in disposable containers with private executable storage, including Python 3.9 on Rocky Linux 9;
  - static checks.

  The runner modes, the linters, `tools/adoption-run.sh`, `tools/mirror-validate.{sh,ps1}` and the Windows script are follow-ups after closure.
- **BREAKING for installations:** the protocol and guard revisions change, so an existing installation must rerun `codex-container --container-setup` with image refresh. Stale artifacts fail closed before the session runs.

## Capabilities

### New Capabilities

- `dependency-mirror`: the operator's read-only dependency mirror. Its 11 requirements take the reference's text unchanged, since it names no wrapper:
  - library management, launch-time profile selection, read-only approved routes;
  - verified upstream connections, a bounded cache;
  - RPM, Maven, PyPI, npm, Cargo and Go clients.

### Modified Capabilities

- `network-egress`:
  - "Operator-selected runtime modes" admits `mirror`, keeping the `provider` default. This is the reference's "Runtime modes with an offline default" and "Offline is the default runtime mode", with Codex's default;
  - ten requirements add the mirror path:
    - the confinement and relay exception;
    - multiplex v2 with reserved provider capacity;
    - the verified mirror upstream and the exact LAN exception;
    - the session lifecycle and the startup report;
    - mirror boundary qualification;
    - the shared session interface and the disclosure wording;
  - one new requirement: the mirror request-visibility disclosure.

  The reference's "Profiles without authentication methods" does not apply: Codex declares methods.
- `container-setup`: six requirements add the `mirror` choice and its notice, its preparation, the saved mode, the `--container-mirror` scope and the skipped authentication. One new requirement: self-contained image build contexts.
- `container-session`: "First-user setup guidance" names `mirror` among the modes that `CODEX_CONTAINER_NETWORK` selects, as the shared help now does.
- `session-container-engine`: the engine's network boundary covers `mirror` sessions and the mirror in `provider` sessions.
- `toolchain-library`: recipes can name dependency mirror profiles.
- `windows-launcher`: the entry and the bootstrap accept `mirror`, and `--container-mirror` reaches the host command.

## Impact

- **Shared files:** the dry run's 43 files, byte for byte. A defect in them pauses this change for a fix in `sandbox-container` under a new tag.
- **Codex's files:**
  - **Build context:** `Containerfile`, `.containerignore`;
  - **Tests:** `tests/test_image_pins.py`, `test_runtime.py`, `test_network_runtime.py`, `test_setup_runtime.py`, `test_setup_wrapper.py` and `tests/run-runtime.sh`;
  - **Documentation:** `README.md`, `AGENTS.md`, `docs/setup.md`, `docs/network-contract.md`, `docs/validation.md`;
  - **Specs:** `openspec/specs/`, at archive.
- **Images:**
  - the runtime image gains one file, `network/revisions.py`;
  - the proxy image, the guard and the qualification reports change with the tag;
  - the engine image does not change.
- **Parity:** Codex's row and the reference row in `docs/network-contract.md`. Copying Codex's row into the reference and the other four wrappers is part of closing the adoption. Claude's ref-37 row reaches Codex when Claude closes its own adoption.
