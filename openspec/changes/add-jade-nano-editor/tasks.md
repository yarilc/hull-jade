# Tasks

**Session rules:**

- **Scratch.** Session scratch goes under `../.scratch/add-jade-nano-editor/`, with one subdirectory and one log per run or subagent. Keep `HULL_TEST_TMPDIR` short, for example `../.scratch/add-jade-nano-editor/u-<name>`, in a new `0700` directory, because the setup tests' `AF_UNIX` paths have a length limit.
- **Subagents.** Independent checks run in parallel subagents on a cheaper, faster model. Each one gets a prepared script that sets the working directory, a `PATH` without `/usr/local/bin` and `HULL_TEST_TMPDIR`, runs under `timeout 590` and writes one log. Read every log yourself before you record a result.
- **Containers.** At most two containers run at once.
- **Unavailable checks.** A check that the session cannot run is recorded as unavailable with its reason, never as a pass.

**Checks.** They come from the `hull-core` test map area `runtime-image` (`tools/test-areas.json`, `map sha256 66ebebee7b9e6b372c06999491f1481aa89a614cdd9c921aaedb522ea39763b9`), limited to Jade's own files: `tests.test_image_pins`, the default runtime mode and `--wrapper`, with the update inventory standing in for `test_update_check`. The shared `test_launcher` and `test_setup` use only fixture profiles, so the reference's record is their evidence.

## 1. Branch and planning commit

- [x] 1.1 From `hull-jade` `main` at `a8932c7`, create the branch `add-jade-nano-editor` with `git switch -c add-jade-nano-editor`. Stage only `openspec/changes/add-jade-nano-editor/`, run `python3 -I .github/scripts/privacy.py staged`, and commit it as `Propose add-jade-nano-editor`. Verify that `openspec validate add-jade-nano-editor --strict` passes, `git status` is clean, and `git log --oneline -2` shows the commit on top of `a8932c7`.

## 2. Install nano in the image recipe

- [x] 2.1 In `Containerfile`, add `nano` between `less` and `patch` in the `apt-get install --no-install-recommends -y` list. Add `    && echo 'unset historylog' >> /etc/nanorc \` right after `    && rm -f /tmp/apt-bootstrap-ca.pem \`. Add no `ENV EDITOR` or `ENV VISUAL`. Verify with `git diff -- Containerfile` that only those two lines are added and that the base digest, `CODEX_VERSION`, the secret mount, the bootstrap and the cleanup are unchanged.
- [x] 2.2 In `tests/test_image_pins.py`, add the `TOOLSET` tuple: the common toolset of `runtime-image` plus `bubblewrap`, `python3` and `nano`. Extend `violations()` to report each `TOOLSET` package missing from the `apt-get install` list, and a missing or misplaced `echo 'unset historylog' >> /etc/nanorc` (it must follow the install in the same step) (design decision 4). Add the mutation cases `missing nano package` and `missing nanorc line` to `test_mutated_recipes_are_rejected`, each asserting a violation that names the missing item. Verify that `python3 -B -m unittest -v tests.test_image_pins` passes and that both new cases are listed.
- [x] 2.3 Lint the recipe with hadolint on both versions: `main`'s `Containerfile` (`git show main:Containerfile` into the scratch directory) and the branch's `Containerfile`, each run as a mounted path, not from stdin. Verify that the branch adds no finding to `main`'s, and log the image reference and digest. If no hadolint image can be pulled in the session, record hadolint as unavailable with the reason.
- [x] 2.4 Under `CHANGELOG.md` `## [Unreleased]` `### Fixed`, add an entry. It says that the Codex runtime image now installs `nano`, the editor named by `EDITOR` and `VISUAL` in every session. Git commits without `-m` and other editor-aware commands therefore work, and nano keeps no history. Existing installations rebuild with `HULL_JADE_MAINTENANCE=1` and rerun setup or qualification. Verify that `git diff -- CHANGELOG.md` adds only that entry, in the existing style.

## 3. Remove the spec exception

- [x] 3.1 Remove the `runtime-image` `"A terminal editor is available in the runtime image"` `omitted` entry (`reference` `7e215bdaae5e7594dfbc9ae00933a8acca73048ea682644ccc024dd526233dca`) from `openspec/reference-exceptions.json`, and keep the other seven entries byte-identical. Verify that `python3 -I -m json.tool openspec/reference-exceptions.json` parses and that `git diff` removes exactly that object.
- [x] 3.2 Do not edit `openspec/specs/`: the delta stays in the change until the Coordinator syncs it at archive time. Commit groups 2 and 3, after `privacy.py staged`, as `Install nano in the Codex runtime image`. Then, from `hull-core`, run `python3 -I tools/propagate.py ../hull-jade hull-ref-22 HEAD`. Verify exit 0 and `requirement work: 3`: the two `range` items of `align-nested-task-limit`, and `runtime-image: A terminal editor is available in the runtime image: missing (before)`, the expected transient item (design decision 6). Also verify that these pass:
  - `openspec validate add-jade-nano-editor --strict`;
  - `openspec validate runtime-image --type spec --strict`;
  - `openspec validate --specs`, with 23 passed as on `main`.

  `openspec validate --specs --strict` already fails on 12 capabilities on `main` at `a8932c7`, with requirement texts longer than 500 characters, outside this change. Do not count it as a regression, and do not fix it here.

## 4. Build the image and run the runtime checks

- [x] 4.1 If the session engine lacks `localhost/hull-jade:latest` built from this branch, and the session cannot pull or fetch, stop. Ask the Coordinator, and through it the user, for an unrestricted session ("Runner modes in change sessions" in the shared memory's `working-practices.md`). In that session:
  - pull `docker.io/library/node:24-bookworm-slim@sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202`;
  - build with `podman build --pull=never --format docker --tag localhost/hull-jade:latest --file Containerfile .`. Add `--label build-inputs-hash=<hash>`, where `<hash>` is the hash that `core_build_inputs_hash` in `launcher/core.sh` computes over `Containerfile`, `.containerignore`, `network/relay.py`, `network/mux.py` and `network/revisions.py`. When the session trusts a host CA, add `--secret id=build-ca,src=/hull-home/ca/bundle.pem`. `--hull-build` refuses the session's TCP engine, so use `podman build` directly.

  Verify that the build completes and that the image's `build-inputs-hash` label equals the computed hash. Log the image ID and `podman run --rm --entrypoint sh localhost/hull-jade:latest -c 'nano --version; grep -n historylog /etc/nanorc'`. If no unrestricted session is granted, record the build and every runtime check in this group as unavailable.
- [x] 4.2 Run `bash tests/run-runtime.sh -k test_tools_and_codex_sandbox_without_capabilities` before extending the case, as the baseline. On the `aarch64` session host, run a copy of the script under the scratch directory with `--user 1000:1000` and `project_root` set to the checkout (`session-environment.md`, "Runner modes"). Verify that the baseline passes on the new image.
- [x] 4.3 Extend `test_tools_and_codex_sandbox_without_capabilities` in `tests/test_runtime.py` (design decision 5). The session script prints:
  - `NANO_OK` after `nano --version` succeeds;
  - `EDITOR_OK` when `command -v "$EDITOR"` is `/usr/bin/nano` and `VISUAL` is `nano`;
  - `NANORC_OK` when the last `set`/`unset historylog` directive in `/etc/nanorc` is `unset historylog`;
  - `UID=$(id -u)`.

  The test asserts the three markers and `UID=<os.getuid()>`, and keeps the existing markers. Verify with `python3 -B -m py_compile tests/test_runtime.py`, then with the same runner command as in 4.2, that the case passes.
- [x] 4.4 Run the rest of the default runtime mode (`tests/test_runtime.py`) in selections that fit two containers, and `--wrapper` (`tests/test_wrapper.py`), from the same runner copy. Verify that every case that can run passes. Record `SessionEngineTests` as unavailable in the session (`newuidmap`), and each case that needs a third container, or fails for the session's reasons, with its reason. A failure caused by the change is fixed in the change. Commit the test edit, after `privacy.py staged`, as `Check nano in a real Codex session`.

## 5. Records and closure checks

- [ ] 5.1 From a disposable `hull-ref-22` clone of `hull-core` in the scratch directory, run `python3 -I tools/render_docs.py --check --target ../../../hull-jade --tag hull-ref-22`. Verify that it passes and that `README.md`, `docs/security.md`, `docs/linux.md`, `docs/codex.md` and `agent/readme-notes.md` are unchanged on the branch.
- [ ] 5.2 Run the credential-free compatibility checks:
  - `python3 -B -m unittest tests.test_image_pins tests.test_reference_copy tests.test_alignment tests.test_agent_profile`, with `HULL_TEST_TMPDIR` set;
  - `python3 -I ../hull-core/tools/legacy-names.py .`;
  - `python3 -I tools/update-check.py inventory` from `hull-core`;
  - `git diff --check main...HEAD`.

  Verify that each passes. Check that `git diff --stat main...HEAD` touches only:
  - `Containerfile`;
  - `tests/test_image_pins.py` and `tests/test_runtime.py`;
  - `openspec/reference-exceptions.json`;
  - `CHANGELOG.md` and `docs/validation.md`;
  - `openspec/changes/add-jade-nano-editor/`.

  It must touch no shared file, main spec, policy or rendered document.
- [ ] 5.3 Add a dated `## Change: add-jade-nano-editor (<date>)` entry at the top of `docs/validation.md`, recording actual evidence:
  - the recipe change, and the `TOOLSET` and `nanorc` checks with their mutations;
  - the hadolint comparison;
  - the base digest, image ID, `build-inputs-hash` and whether `build-ca` was used;
  - the `nano --version` and `grep -n historylog /etc/nanorc` output;
  - the runtime and `--wrapper` results;
  - the render check, the compatibility checks, the update inventory and `openspec validate`;
  - the `propagate.py` report, with the transient `missing (before)` item explained;
  - every unavailable check with its session reason, and the checks that shared an engine;
  - the maintenance note: `HULL_JADE_MAINTENANCE=1 ./hull-jade.sh --hull-build`, then `./hull-jade.sh --hull-setup` or `--hull-qualify`;
  - a "Follow-up after closure" list.

  Verify that the entry keeps passed, failed and unavailable evidence apart. Run markdownlint (`davidanson/markdownlint-cli2`) over `CHANGELOG.md`, `docs/validation.md` and the change artifacts, and record it as unavailable if the image cannot be pulled. Verify that it reports no findings beyond the kinds the existing records accept (MD013 on table and long lines).
- [ ] 5.4 Commit the record, after `privacy.py staged`, as `Record add-jade-nano-editor`. Then run `git diff --check main...HEAD` again and `python3 -I .github/scripts/privacy.py check --ref refs/heads/add-jade-nano-editor`. Verify that both pass, that `git status` is clean, and that `main` still points at `a8932c7`.
- [ ] 5.5 Check the contents of `../.scratch/add-jade-nano-editor/`, then remove it. Verify that the directory no longer exists. Stop here: the Runner does not sync specs, archive, merge, update the shared memory, delete the branch or push.

## Follow-up after closure

- The user pushes `hull-jade` `main` after the Coordinator's merge. Then check hosted CI on the exact commit.
- At the next product release's host runs, run the default runtime mode and `--wrapper` in full on WSL and on the macOS Podman Machine, `SessionEngineTests` included. Record the results in the release record.
- After rebuilding an installed release on the Mac and on Windows, open a session and run `git commit` without `-m` in a disposable repository. Confirm that nano opens and that no history-directory warning appears.

## Workflow follow-up

These steps belong to the Coordinator, after the Runner stops:

- Run `openspec-verify-change` on the branch, and request revisions through `openspec-update-change` if needed.
- Sync the delta into `openspec/specs/runtime-image/spec.md`. Then, from `hull-core`, check that `python3 -I tools/propagate.py ../hull-jade hull-ref-22 HEAD` reports only the two `range` items of `align-nested-task-limit`, with no stale, unknown or unneeded exception and no `omitted-present` departure. Check that `openspec validate runtime-image --type spec --strict` still passes. Archive the change.
- Merge `add-jade-nano-editor` into `main` with `--no-ff` as `Merge add-jade-nano-editor`. Run `privacy.py check` on `main`.
- In a `hull-core` commit, remove the "`hull-jade` image editor" candidate from the shared memory's `open-items.md`, add a `status.md` line, and update their `Updated:` lines and the index.
- Push only when the user asks, and delete the merged branch after the push.
- Merge before `hull-jade` adopts `hull-ref-23`. That adoption's spec check then starts without this exception, and its edits of `tests/test_runtime.py` land on top of this change.
