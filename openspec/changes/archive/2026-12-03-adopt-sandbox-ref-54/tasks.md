# Tasks

**Where checks run:**
- Host Python 3.11 for the checklist's unit entry, with `SANDBOX_TEST_TMPDIR` on a new workspace directory removed afterwards.
- `docgen:1.0.0` for the unit discovery, and the Rocky 9 image (`c7307cfbcff9`) for the Python 3.9 compile.
- The session engine for the runtime modes.
- Independent checks run at the same time, each on a Haiku subagent. Their reports are checked against the logs. A failure caused by the parallel load is rerun alone, and both results are recorded.

## 1. Shared files and entry

- [x] 1.1 Stash this change directory, run `python3 -I ../sandbox-container/tools/propagate.py . sandbox-ref-38 sandbox-ref-54 --apply` from `sandbox-container` against this checkout, and restore the directory (design D1).

  Verify:
  - the branch is `adopt-sandbox-ref-54`;
  - 36 files modified, 3 added and 12 removed, with the manifest on `sandbox-ref-54` (`c712cd3`);
  - the rendered `README.md` and six guides exist.

- [x] 1.2 Write `codex-container.sh` as the `sandbox-ref-54` reference entry with `sandbox-container` replaced by `codex-container`. Verify that it differs from the mapped reference entry in nothing, and that `bash -n` passes.

## 2. Documentation

- [x] 2.1 Map each `##` and `###` section of the old `README.md` (from `HEAD`) to where its content lives after the render, using the four destinations of design D2. Write `agent/readme-notes.md` with the Codex-specific facts of design D2, including:
  - the `CODEX_YOLO` accepted values;
  - the `openai-api-docs` hosts;
  - the "Updating pinned image inputs" heading.

  Re-render with `python3 -I ../sandbox-container/tools/render_docs.py --target . --tag sandbox-ref-54`.

  Verify:
  - `--check` passes, and the rendered `README.md` includes the notes;
  - every fact that a delta requirement assigns to a rendered file or to the notes is present there.

- [x] 2.2 Update `AGENTS.md` (design D4):
  - "Project Structure": the macOS entry paragraph, the rendered docs with `agent/readme-notes.md`, no `mirror-catalog/`, and `docs/windows.md`;
  - "Shared and agent-specific files": `test_macos_launcher.py` in the list;
  - "Testing Guidelines": opens with the adoption checklist and Codex's own modules, without `--shared` or the shared launcher tests;
  - "Security & Configuration": the image update procedure in the README's Codex notes.

  Point `docs/setup.md` to `docs/toolchains.md` and to the Windows CA section of `docs/windows.md`. Check the plan's 17 review lines.

  Verify that no file outside `openspec/` and `docs/validation.md` links a README section the render removed (`grep` for `README.md#` and `README "`).

## 3. Narrow perimeter

- [x] 3.1 In `tests/run-runtime.sh`:
  - make `--wrapper` run `test_wrapper.py` only;
  - remove `--shared`, its module list and its empty-pattern branch;
  - find the engine's Unix socket as the reference's and Claude's runners do: the session container engine's socket when `CONTAINER_HOST` is `tcp://127.0.0.1:2375`, and the reported socket without its `unix://` prefix otherwise (operator's decision during apply, design D4).

  Verify that `migration_notes()` of `../sandbox-container/tools/propagate.py` returns no line for this checkout, and that `bash -n` passes.

- [x] 3.2 In `tests/test_network_runtime.py` (design D4):
  - keep the 8 cases the map keeps for Codex, `test_provider_uses_real_proxy_and_cleans_resources` (instantiated by `tests/test_guard.py`), and the helpers they and `tests/test_guard.py` use;
  - remove the other 18 cases and the helpers only they used;
  - install every path of `qualification_records.SHARED_CODE` instead of the hand-written list and the catalog copies;
  - give the workspace a random suffix.

  Verify that the module and `test_guard` import in Docgen, and that the Python 3.9 compile passes.

- [x] 3.3 In `tests/test_runtime.py` (design D4):
  - random workspace suffixes in each class that starts sessions;
  - the session-engine listing on the run's prefix;
  - `TMPDIR` on the native volume in `RuntimeTests`.

  Verify the Python 3.9 compile.

- [x] 3.4 Adapt `test_qualification_probe_receives_no_codex_arguments` in `tests/test_wrapper.py` to the `sandbox-ref-54` offline probe, which runs only in the gate's canonical scratch tree (design D4). Verify that `tests.test_wrapper` passes in Docgen.

- [x] 3.5 In `tests/test_runtime.py`, make `test_containerized_caller_with_remapped_socket` accept the reported socket as a `unix://` URL as well as a bare path, as the runner does (operator's decision during apply, design D4). Verify that the case passes alone in the default mode and that the Python 3.9 compile passes.

## 4. Images and verification

- [x] 4.1 Build `localhost/codex-guard-toolchain:development` from `network/guard-build.Containerfile` and `localhost/codex-cli:latest` with `--container-build` through a runner container (design D5). Record their IDs, or the reason they could not be built.

- [x] 4.2 Run the static and unit checks of design D6:
  - `git diff --check`;
  - `bash -n codex-container.sh agent/launcher.sh launcher/core.sh tests/run-runtime.sh`;
  - `bash ../sandbox-container/tools/shellcheck.sh .`;
  - the render check;
  - the checklist's unit entry on the host;
  - Codex's unit discovery in Docgen;
  - `openspec validate adopt-sandbox-ref-54`, and `--strict` with only the inherited warning.

- [x] 4.3 Run the checklist's runtime modes in two waves on Haiku subagents: `--qualification`, `--network` and the default mode, then `--wrapper` and `--setup-runtime`. Rerun alone any failure caused by the parallel load.

## 5. Record

- [x] 5.1 Add the section `## Adoption of sandbox-ref-54: <date>` at the end of `docs/validation.md`:
  - the plan's summary and the checklist with `map sha256`;
  - each command's result;
  - the README section map;
  - the image IDs and the parallel load;
  - the unavailable checks with their reason;
  - the follow-up as pending.

  Add this adoption's results to Codex's "Real enforcement" parity cell (design D7).

## Follow-up after closure

- On WSL and on the native Linux host, with the release: `bash tools/adoption-run.sh ../codex-container sandbox-ref-38 sandbox-ref-54` from `sandbox-container`.
- On Windows PowerShell 5.1: `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>`.
- On Apple Silicon with rootless libkrun: setup and launch through the Darwin dispatch, with the `docs/macos.md` checklist.
- After the five adoptions: copy Codex's parity row into `sandbox-container` and the other wrappers.

## Workflow follow-up

- Sync the specs, archive the change, commit on `adopt-sandbox-ref-54` and merge into `main` when the operator asks.
