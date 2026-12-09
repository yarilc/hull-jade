# Tasks

## 1. Adopt `hull-ref-13` and migrate the wrapper-owned files

- [x] 1.1 Run `tools/propagate.py ../hull-jade hull-ref-12 hull-ref-13` as a dry run, review its `review:` lines and apply it on `adopt-hull-ref-13`; keep hand-written lists and the seven-row parity table intact.
- [x] 1.2 Move the `agent_help` text verbatim to `agent/help.txt`, remove the hook from `agent/launcher.sh`, render `help/` with `tools/render_docs.py` and verify with `--check`.
- [x] 1.3 Remove the OpenSpec ARG, npm install and version check from `Containerfile`, keep the pinned Codex install and its CA trust, and update `tests/test_image_pins.py`, `tests/test_runtime.py`, `docs/codex.md` and `agent/readme-notes.md` to assert and document the absence. Note that this wrapper has no `tests/image-smoke.sh`.
- [x] 1.4 Write the proposal, design, tasks and the delta specs of the applicable reference capabilities; validate the change strictly.

## 2. Verify in the working session

- [x] 2.1 Run the propagated checklist's host unit triad with a private `HULL_TEST_TMPDIR`, the legacy-name check and the rendered-doc check with `--check`.
- [x] 2.2 Run `git diff --check`, `bash -n` on the entry scripts and `agent/launcher.sh`, and strict validation of the change and the main specs; record the pre-existing long-requirement warnings.
- [x] 2.3 Run the credential-free Codex-profile, image-pin and wrapper suites (`test_agent_profile`, `test_wrapper`, `test_setup_wrapper`, `test_image_pins`, plus the host manifest/alignment checks) and record their counts.
- [x] 2.4 Record the five runner modes as unavailable because the wrapper images are absent and `podman` cannot pull from `localhost`; keep them as follow-up work.
- [x] 2.5 Append the `Adoption of hull-ref-13 (2026-12-09)` entry to `docs/validation.md` with the checklist map digest, one row per command, the reference evidence and the pending follow-ups.

## 3. Close the change

- [x] 3.1 Archive `adopt-hull-ref-13` so the main specs are synchronized, and record the archive directory.
- [x] 3.2 Commit on `adopt-hull-ref-13`, merge `--no-ff` into `main` and leave `main` clean without pushing.

## Follow-up after closure

- on WSL or the native Linux host, from hull-core: bash tools/adoption-run.sh /Volumes/SSD1/Workspace/sandboxes/hull-jade hull-ref-12 hull-ref-13
- copy the Darwin dispatch from the reference Bash entry into the wrapper Bash entry, then verify setup and launch on Apple Silicon with rootless libkrun using the docs/macos.md checklist
- on a Windows host, from hull-core: .\tools\windows-validate.ps1 -Checkout <the Windows checkout>, on Windows PowerShell 5.1
