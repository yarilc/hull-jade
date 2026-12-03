# Design

## Context

See `proposal.md` for motivation and scope.

**Reference range and dry run:**
- `tests/test_reference_copy.py` currently pins `sandbox-ref-54` at commit `c712cd3b3eff0175f8ba767ebc940c52bdeb98f2`.
- Target tag `sandbox-ref-55` in `../sandbox-container` resolves to `22391588aaca1e6d65092c23850324059a534f8a`.
- Both commits and `sandbox-ref-55` exist in `../sandbox-container`, while local tag refs `sandbox-ref-37` through `sandbox-ref-54` are absent there. A read-only dry run succeeded from a disposable local clone of `../sandbox-container` with `sandbox-ref-54` recreated at `c712cd3b3eff0175f8ba767ebc940c52bdeb98f2`.
- Dry-run plan:
  - 9 modified shared files: `launcher/core.sh`, `launcher/macos/entry.py`, `launcher/macos/guest.py`, `launcher/windows/core.ps1`, `setup/launch.py`, `setup/setup.py`, `tests/test_macos_launcher.py`, `tests/test_setup.py`, `tests/windows/shim_tests.ps1`.
  - 0 added, 0 removed, 0 not adopted; 0 review lines; 0 migration notes.
  - Current-state references: `AGENTS.md` (1), `docs/setup.md` (1), `docs/network-contract.md` (4 moved, 1 kept).
  - Rendered docs: `README.md`, `docs/macos.md`, `docs/windows.md`.
  - Reference changes in range:
    - `fix-runtime-ca-staging-path` (`archive/2026-12-03-fix-runtime-ca-staging-path`, `specs: none`) — already satisfied in `codex-container/tests/test_runtime.py` (`RuntimeTests.setUp` sets `TMPDIR` to `self.native` under `SANDBOX_TEST_STATE_ROOT`, adopted in `2026-12-03-adopt-sandbox-ref-54`).
    - `simplify-container-setup` (`archive/2026-12-03-simplify-container-setup`, `specs: container-setup, macos-launcher, windows-installation, windows-launcher`).
  - Checklist (`tools/test-areas.json` sha256 `f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b`):
    - host unit: `tests.test_reference_copy`, `tests.test_alignment`, `tests.test_agent_profile`;
    - runner modes: `--setup-runtime`, `--qualification`, `--wrapper`, default (`tests/run-runtime.sh`), `--network`;
    - images needed: `localhost/codex-cli:latest`, `localhost/codex-guard-toolchain:development`.

**Current Codex files:**
- `codex-container.sh` already matches the `sandbox-ref-55` reference Bash entry (including the Darwin dispatch adopted at `sandbox-ref-54`). `codex-container.ps1` already matches `sandbox-container.ps1`.
- `tests/run-runtime.sh` already implements the narrow adoption perimeter (no `--shared` mode; `--wrapper` runs `test_wrapper.py` only).
- `tests/test_setup_wrapper.py` invokes `--container-setup` for all full-questionnaire PTY tests and checks only `--container-setup` in standalone/help tests.
- `tests/test_setup_runtime.py` invokes `--container-setup` for full-questionnaire provider/offline/unrestricted acceptance and unconditionally answers the provider acknowledgement prompt on all three provider runs against the same installation root.
- `docs/setup.md` still documents the single full-questionnaire `--container-setup` flow and states that the provider acknowledgement is never saved and is asked on every run; `agent/readme-notes.md` still states that Windows setup offers device-code sign-in directly.

**Observed working session:**
- Linux `aarch64` (`7.2.11-300.fc45.aarch64`), rootless Podman `6.2.0` (`cgroupfs`) at `CONTAINER_HOST=tcp://127.0.0.1:2375`, host Python `3.11.2`.
- Available local images: `localhost/docgen:1.0.0`, `localhost/al2023-systemd:1.0.0`, and Rocky Linux 9 (`21dfb2320b56`). `localhost/codex-cli:latest`, `localhost/codex-guard-toolchain:development`, ShellCheck, and PowerShell images are not currently loaded in the session engine.
- `$HOME`, `/tmp`, and `/var/tmp` are `noexec`; host unit runs use a disposable `SANDBOX_TEST_TMPDIR` under the workspace mount.

## Goals / Non-Goals

**Goals:**
- Keep `codex-container`'s shared files and manifest byte-identical to `sandbox-container` tag `sandbox-ref-55`.
- Keep Codex-owned setup documentation (`docs/setup.md`, `agent/readme-notes.md`) and rendered guides (`README.md`, `docs/macos.md`, `docs/windows.md`) accurate for basic and advanced setup.
- Exercise both basic (`--container-setup`) and advanced (`--container-advanced-setup`) flows against Codex's real profile and fixtures, without real credentials.
- Validate in the working session using the propagation checklist and record results and session limitations accurately in `docs/validation.md` and `docs/network-contract.md`.

**Non-Goals:**
- Editing any shared file in `codex-container` (defects in shared code must be fixed in `sandbox-container` first).
- Modifying `codex-container.sh`, `codex-container.ps1`, `Containerfile`, `.containerignore`, `agent/profile.json`, `agent/policies/default.json`, `agent/launcher.sh`, or `tests/test_runtime.py`.
- Building the session container engine image or running nested rootless engine tests where the session cannot nest engines.
- Copying Codex's parity row into `sandbox-container` or sibling wrappers (deferred until all wrapper adoptions complete).
- Running host-only follow-up checks (WSL/Rocky 9 `adoption-run.sh`, Windows PowerShell 5.1, Apple Silicon Podman Machine, or real OpenAI login) during the working session.

## Decisions

### D1. Running `tools/propagate.py` cleanly when `sandbox-ref-54` is missing locally

- Use `tools/propagate.py` rather than hand-copying files so the manifest, byte-identity checks, doc-reference updates, and template rendering all run through the sanctioned path.
- If `sandbox-ref-54` is still absent in `../sandbox-container`, create a disposable `git clone --shared` of `../sandbox-container` inside a temporary directory whose **basename is `sandbox-container`** (for example `<scratch>/sandbox-container`), and add a local tag `sandbox-ref-54` pointing to `c712cd3b3eff0175f8ba767ebc940c52bdeb98f2`.
  - *Rationale / subtle constraint observed in dry run:* `propagate.py` derives the sibling name in `tests/test_reference_copy.py` (`SIBLING = ROOT.parent / '<name>'`) from its own repository directory basename. Naming the disposable clone anything other than `sandbox-container` rewrites `SIBLING` to the scratch folder name; using basename `sandbox-container` leaves `SIBLING = ROOT.parent / 'sandbox-container'` untouched while never mutating `../sandbox-container`.
- Because `propagate.py` refuses any untracked or uncommitted files in the target checkout, temporarily move `openspec/changes/adopt-sandbox-ref-55` outside `codex-container` before running `--apply`, restore it unconditionally immediately after `--apply` creates and switches to branch `adopt-sandbox-ref-55`, and delete the disposable clone.
- *Alternative considered:* creating the missing `sandbox-ref-54` tag directly in `../sandbox-container`. Rejected because planning and adoption for `codex-container` should not mutate another repository's git refs.

### D2. Codex-owned documentation and template rendering

- `propagate.py --apply` renders `README.md`, `docs/macos.md`, and `docs/windows.md` from `sandbox-ref-55` templates and updates tag/commit references in `AGENTS.md`, `docs/setup.md`, and `docs/network-contract.md`.
- Update `agent/readme-notes.md` (Provider profiles section): change the Windows sign-in sentence so it reflects that basic setup prints pending `codex-container.ps1 login --device-auth` instructions while `--container-advanced-setup` offers optional device-code sign-in inside the Podman machine. Re-render `README.md` with `python3 -I ../sandbox-container/tools/render_docs.py --target . --tag sandbox-ref-55` and verify with `--check`.
- Update `docs/setup.md` to match `sandbox-ref-55`:
  - Replace the single-questionnaire description in "Choices and preparation" with the basic (`--container-setup`) prompt table (`4g`, `2`, `512`, host CA `no`, `/etc/ssl/certs/ca-certificates.crt` readable inside the Linux Podman Machine on Windows/macOS), Codex's basic defaults (`provider` mode with `openai-account` or compatible saved method, `CODEX_YOLO` enabled, shared state and current workspace on fresh installs, preserved omitted defaults on rerun), verified-service requirement for basic setup, and `--container-advanced-setup` for full configuration, `systemctl --user` activation, unrestricted fallback, separate refresh/apply prompts, and optional login.
  - Update the provider/mirror acknowledgement paragraphs (replacing the outdated "required on every setup run ... and is not saved" statement) to describe independent per-mode persistence in `<installation>/network-acknowledgements.json` shared across both setup commands, and include `developers.openai.com` in the listed `openai-account` hosts to match `agent/profile.json`.
  - Update the Windows and Readiness sections for `--container-install` running basic setup, `--container-advanced-setup` offering optional login and configurable machine paths, the machine-local CA bundle path, and setting `CODEX_CONTAINER_WSL_INSTALLATION` before basic setup or launching when installed elsewhere.
  - Update the `container-setup` requirement coverage table at the end of `docs/setup.md` to include `Basic setup questions and defaults` and accurate command behavior.
- Note `--container-advanced-setup` in `AGENTS.md` alongside `--container-setup` in the development commands block while keeping `AGENTS.md` concise.

### D3. Adapting Codex-owned acceptance tests

- **`tests/test_setup_wrapper.py`:**
  - Extend `test_setup_entry_rejects_pipes_and_mixed_arguments_but_help_is_independent`, `test_missing_mode_keeps_help_setup_and_fixed_qualification_dispatch`, and `test_managed_help_bypasses_corrupt_json_python_and_podman` to test `--container-advanced-setup` alone (non-TTY), combined with other flags or `--container-setup`, and combined with `--container-help` (asserting `--container-advanced-setup` appears in help output).
  - Route the existing full-questionnaire PTY tests (`test_pty_questionnaire_before_invalid_provider_runtime_and_missing_image`, `test_setup_plan_names_unenforced_budgets_without_a_question`, `test_setup_without_a_launch_service_offers_only_unrestricted_networking`, `test_questionnaire_cancellation_has_no_mutation`, and `test_managed_rerun_reviews_saved_defaults_without_inheriting_launch_values`) to `--container-advanced-setup`.
  - Add `basic-refresh-failure` to `HARNESS` (matching `sandbox-container`'s `tests/test_setup_wrapper.py` pattern) and add two Codex basic-setup PTY tests:
    - `test_basic_pty_reuses_acknowledgement_after_failed_refresh`: verifies Codex basic setup selects `provider`, `account`, enables Codex permission bypass, asks only the four basic prompts (`Agent memory limit`, `Agent CPU limit`, `Agent process limit`, `Trust a host CA bundle`) plus the first-use provider acknowledgement, skips the provider acknowledgement on the second run even after an injected refresh failure, omits refresh/apply/lifetime/installation-dir/CA-bundle/login prompts, and leaves the previous `current` release selected.
    - `test_basic_requires_a_verified_service_without_asking_or_mutating`: verifies `--container-setup` without a verified service exits 1 with `No verified same-host Podman launch service` and `--container-advanced-setup` guidance, without offering unrestricted networking or mutating `$HOME`.
- **`tests/test_setup_runtime.py`:**
  - Switch `setup_run` to `--container-advanced-setup` so the real-engine acceptance test continues driving the full questionnaire (fresh provider + CA, old-proxy rejection, provider rerun, offline switch, failed-smoke rollback, and unrestricted + relocated command).
  - Check whether `mode` is already present in `self.root / 'network-acknowledgements.json'` before adding the acknowledgement prompt in `answers()`, so the first provider run answers `yes` and persists `["provider"]`, while the subsequent failing old-proxy run and provider rerun skip the notice without stalling `pty_run`; assert the persisted acknowledgement record.
- **`tests/test_runtime.py`:** keep unchanged; `RuntimeTests.setUp` already exports `TMPDIR` on `self.native` (`SANDBOX_TEST_STATE_ROOT`), satisfying `fix-runtime-ca-staging-path`.

### D4. Session verification, image handling, and validation record

- **Static and unit checks (always run in the session):**
  - `git diff --check`
  - `bash -n codex-container.sh agent/launcher.sh launcher/core.sh tests/run-runtime.sh`
  - `python3 -I ../sandbox-container/tools/render_docs.py --target . --tag sandbox-ref-55 --check`
  - Python 3.9 syntax compilation (`py_compile`) of modified test files inside the Rocky 9 image (`21dfb2320b56`)
  - `SANDBOX_TEST_TMPDIR=<workspace scratch> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` (the checklist's host unit entry) and `tests.test_setup_wrapper` (plus `docgen:1.0.0` unit discovery of Codex's setup/wrapper suites)
  - `openspec validate adopt-sandbox-ref-55 --strict`
  - `bash ../sandbox-container/tools/shellcheck.sh .` and `bash ../sandbox-container/tools/powershell.sh .` if their pinned images are available; otherwise record them as unavailable in the session with exact reasons.
- **Checklist runtime modes (`--setup-runtime`, `--qualification`, `--wrapper`, default, `--network`):**
  - Check whether `localhost/codex-cli:latest` and `localhost/codex-guard-toolchain:development` exist or can be built cleanly in the working session (via a runner container mounting the session engine's Unix socket, as in `adopt-sandbox-ref-54` D5).
  - If prepared, run independent modes in parallel using fast subagents (rerunning any parallel load-interference failure alone and recording both outcomes).
  - If images cannot be prepared in the session or a mode fails purely due to session limits (e.g., `cgroupfs` budgets, no nested rootless engine for engine-image qualification), record each unavailable check and its reason in `docs/validation.md` per `AGENTS.md`, without blocking closure.
- **Record and parity:**
  - Append `## Adoption of sandbox-ref-55: <date>` to `docs/validation.md` using the `propagate.py` template, keeping `checklist map: tools/test-areas.json sha256 f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b`, every session command's result, unavailable checks, and pending follow-ups.
  - Update Codex's "Real enforcement" cell in `docs/network-contract.md` alongside the "Contract adoption" cells moved by `propagate.py`.

## Risks / Trade-offs

- **[Basic setup changes previously customized mode, budgets, or YOLO on rerun]** → `docs/setup.md` and the rendered guides clearly state basic setup's effective defaults (`provider`, `CODEX_YOLO` enabled, `4g`/`2`/`512`, CA `no`) and point users with customized setups to `--container-advanced-setup`.
- **[Disposable reference clone basename rewrites `SIBLING` in `test_reference_copy.py`]** → D1 mandates naming the disposable clone directory `sandbox-container` and verifying `tests/test_reference_copy.py` keeps `SIBLING = ROOT.parent / 'sandbox-container'` and passes `tests.test_reference_copy`.
- **[Untracked planning directory causes `propagate.py --apply` clean-tree refusal]** → Temporarily move `openspec/changes/adopt-sandbox-ref-55` outside the checkout during `--apply` and restore it unconditionally on exit (D1).
- **[`test_setup_runtime.py` stalls on skipped provider acknowledgement]** → D3 checks `network-acknowledgements.json` before queueing the acknowledgement answer, matching the new persistent-acknowledgement contract across repeated runs and failed-candidate rollbacks.
- **[Basic setup refreshes prepared images even when an earlier release is valid]** → Refresh failure rollback is explicitly exercised by `test_basic_pty_reuses_acknowledgement_after_failed_refresh` in `tests/test_setup_wrapper.py`, preserving the active release and recorded acknowledgement.
- **[Missing runtime or linter images in the working session]** → Per `AGENTS.md`, record unavailable session checks transparently in `docs/validation.md` with exact reasons and track host verification under `Follow-up after closure`.

## Migration Plan

Move `codex-container`'s reference pin from `sandbox-ref-54` to `sandbox-ref-55` on branch `adopt-sandbox-ref-55`, validate in the working session, and merge into `main`. Existing installations remain readable; the first `provider` or `mirror` acknowledgement is recorded in `<installation>/network-acknowledgements.json` by either setup command, and a failed candidate preserves the previous active release. Rollback is a revert of the adoption merge commit; host verification (`adoption-run.sh` on WSL/Rocky 9, Windows PowerShell 5.1, and Apple Silicon Podman Machine) follows closure.
