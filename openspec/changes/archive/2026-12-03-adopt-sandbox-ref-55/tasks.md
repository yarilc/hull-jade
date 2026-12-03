# Tasks

## 1. Adopt shared files and update documentation

- [x] 1.1 Apply `tools/propagate.py` from `sandbox-ref-54` (`c712cd3b3eff0175f8ba767ebc940c52bdeb98f2`) to `sandbox-ref-55` (`22391588aaca1e6d65092c23850324059a534f8a`) per design D1 (temporarily holding `openspec/changes/adopt-sandbox-ref-55` outside the checkout for the clean-tree check, and using a disposable `sandbox-container`-named clone if `sandbox-ref-54` is absent locally). Verify branch `adopt-sandbox-ref-55` is checked out, all 9 shared files match `sandbox-ref-55`, `tests/test_reference_copy.py` pins `22391588aaca1e6d65092c23850324059a534f8a` with `SIBLING = ROOT.parent / 'sandbox-container'`, and `SANDBOX_TEST_TMPDIR=<workspace scratch> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` passes (removing the scratch directory afterwards).
- [x] 1.2 Update Codex-owned `docs/setup.md`, `agent/readme-notes.md`, and `AGENTS.md` per design D2 (covering basic `--container-setup` vs `--container-advanced-setup`, Codex's `provider`/`openai-account`/`CODEX_YOLO` basic defaults, persistent independent `provider`/`mirror` acknowledgements in `network-acknowledgements.json`, Windows `--container-install` / advanced optional login / machine CA bundle path, and the updated requirement coverage table), then re-render `README.md` with `python3 -I ../sandbox-container/tools/render_docs.py --target . --tag sandbox-ref-55`. Verify `python3 -I ../sandbox-container/tools/render_docs.py --target . --tag sandbox-ref-55 --check` passes and the updated docs match the four delta specs.

## 2. Adapt Codex-owned setup tests

- [x] 2.1 Update `tests/test_setup_wrapper.py` per design D3: route the existing full-questionnaire PTY tests to `--container-advanced-setup`, extend standalone/pipe/mixed-argument and `--container-help` precedence tests for `--container-advanced-setup`, and add `test_basic_pty_reuses_acknowledgement_after_failed_refresh` (verifying Codex `provider`/`account`/YOLO/short prompts, acknowledgement reuse across failed refresh, and preserved `current` release) and `test_basic_requires_a_verified_service_without_asking_or_mutating`. Verify `SANDBOX_TEST_TMPDIR=<workspace scratch> python3 -m unittest tests.test_setup_wrapper -v` passes (removing the scratch directory afterwards) and Python 3.9 `py_compile` succeeds in the Rocky 9 image (`21dfb2320b56`).
- [x] 2.2 Update `tests/test_setup_runtime.py` per design D3: route `setup_run` to `--container-advanced-setup`, check `self.root / 'network-acknowledgements.json'` before adding the provider/mirror acknowledgement prompt so repeated provider runs (including the failing old-proxy candidate and rerun) skip the notice as specified, and assert persistence of `network-acknowledgements.json`. Confirm `tests/test_runtime.py` preserves its native-volume `TMPDIR` staging (`fix-runtime-ca-staging-path`). Verify Python 3.9 `py_compile` succeeds in the Rocky 9 image (`21dfb2320b56`) and module import passes in `localhost/docgen:1.0.0`.

## 3. Session integration validation and record

- [x] 3.1 Run static checks and the propagation checklist (`tools/test-areas.json` sha256 `f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b`) per design D4: `git diff --check`, `bash -n codex-container.sh agent/launcher.sh launcher/core.sh tests/run-runtime.sh`, `openspec validate adopt-sandbox-ref-55 --strict`, host unit checklist (`tests.test_reference_copy`, `tests.test_alignment`, `tests.test_agent_profile`), plus `shellcheck.sh`, `powershell.sh`, and the five runner modes (`--setup-runtime`, `--qualification`, `--wrapper`, default `tests/run-runtime.sh`, `--network`) where their required images and engine capabilities are available in the session (running independent suites in parallel on fast subagents, rerunning any parallel load-interference failure alone, and noting unavailable checks with exact reasons). Verify every supported check passes with zero regressions.
- [x] 3.2 Append `## Adoption of sandbox-ref-55: <date>` to `docs/validation.md` with the propagation summary, `checklist map` sha256, per-command results, unavailable session checks with reasons, and pending follow-ups, and update Codex's "Real enforcement" parity cell in `docs/network-contract.md`. Verify `git diff --check` and `openspec validate adopt-sandbox-ref-55 --strict` pass.

## Follow-up after closure

- On WSL or the native Linux host, from `sandbox-container`: `bash tools/adoption-run.sh ../codex-container sandbox-ref-54 sandbox-ref-55`.
- On Apple Silicon with rootless `libkrun` Podman Machine (`codex-container.sh` already carries the Darwin dispatch from `sandbox-ref-54`): verify `--container-setup`, `--container-advanced-setup`, and session launch using the `docs/macos.md` checklist.
- On a Windows host, from `sandbox-container`: `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>` on Windows PowerShell 5.1.
- After the five wrapper adoptions complete: copy Codex's parity row into `sandbox-container` and the other wrappers.

## Workflow follow-up

- Sync the delta specs into main specs, archive `adopt-sandbox-ref-55`, commit on `adopt-sandbox-ref-55`, and merge into `main` when the operator asks.
