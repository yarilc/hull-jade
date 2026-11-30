# Tasks

Every check below runs in the working session. A check the session cannot run, or one that fails because of the session's environment, is recorded in `docs/validation.md` with its reason and moves to the follow-up.

Host unit tests use `SANDBOX_TEST_TMPDIR` on a new directory, `S=/mnt/d/Workspace/sandboxes/.scratch/codex-ref37-run`. Container sweeps run offline, with the checkout mounted at its own path and a private executable `tmpfs` (`mode=0700`) as `SANDBOX_TEST_TMPDIR`.

## 1. Adopt the shared files of `sandbox-ref-37`

- [x] 1.1 Copy the tag's shared files with `tools/propagate.py` (D1).
  - **Before:** check that `sandbox-ref-37` exists in `sandbox-container` and that `codex-container` is clean on `main` apart from this change directory.
  - **Copy:**
    - run `git stash push -u -- openspec/changes/adopt-sandbox-ref-37`;
    - from `sandbox-container`, run `python3 -I tools/propagate.py ../codex-container sandbox-ref-36 sandbox-ref-37`, then the same with `--apply`;
    - in `codex-container`, run `git stash pop`.
  - **Verify:**
    - the plan matches the proposal: 33 modified, 10 added, 0 removed, none not adopted, `docs/network-contract.md (4, 12 kept)` and 63 review lines;
    - the branch is `adopt-sandbox-ref-37`, and the change directory is back;
    - `tests/test_reference_copy.py` names `sandbox-ref-37` and `be3756828e78aef03770ad8ad9d273051bfe2311`;
    - `codex-container.ps1` and `.gitattributes` need no copy;
    - `python3 -B -m unittest tests.test_reference_copy tests.test_alignment -v` passes on the host.

## 2. Codex's build context, tests and runner

- [x] 2.1 Make the build context name `network/revisions.py` (D2).
  - **Build context:** the `Containerfile` line becomes `COPY network/relay.py network/mux.py network/revisions.py /opt/sandbox-egress/`, and `.containerignore` admits `!network/revisions.py`.
  - **`tests/test_image_pins.py`:**
    - `test_build_context_admits_only_the_relay_inputs` expects the new `COPY` line and `network/revisions.py` among the admitted entries;
    - add the reference's `BuildContextTests` and the helper it calls, from `sandbox-container/tests/test_image_pins.py` at the tag.
  - **`tests/test_runtime.py`:** `test_build_context_excludes_sensitive_and_unrelated_files` places and expects `network/revisions.py`.
  - **Verify:**
    - `python3 -B -m unittest tests.test_image_pins -v` passes on the host, `BuildContextTests` included;
    - with the `COPY` line reverted in a scratch copy, `BuildContextTests` fails, naming `revisions`;
    - `python3 -B -m py_compile tests/test_runtime.py` passes.
- [x] 2.2 Update `tests/test_network_runtime.py` (D3).
  - `setUp()` copies `setup/mirrors.py` and `setup/mirror-catalog/` into the fixture installation.
  - The `protocol` readiness case replaces ` mux=2` with ` mux=1`.

  Verify:
  - `python3 -B -m py_compile tests/test_network_runtime.py` passes;
  - `grep -n "mux=1', ' mux=2'" tests/test_network_runtime.py` finds nothing;
  - the module's classes skip without the runtime opt-in.
- [x] 2.3 Update `tests/test_setup_runtime.py` (D3).
  - It expects `enforced revision=abi3-seccomp-mux-v2`.
  - The historical-proxy mutation removes ` tls={ENFORCEMENT}` from the readiness line of `network/proxy.py`, and asserts that the mutated text differs from the original.
  - `answers()` asks for authentication only in `provider` and `unrestricted`, answers the `mirror` acknowledgement, and gives the egress runtime directory for `mirror` and `provider`.

  Verify:
  - `python3 -B -m py_compile tests/test_setup_runtime.py` passes;
  - a one-line check shows that the mutation's search text occurs exactly once in the copied `network/proxy.py`;
  - the module skips without the runtime opt-in.
- [x] 2.4 Update `tests/test_setup_wrapper.py` (D3).
  - `answers()` follows the same questionnaire as 2.3.
  - `test_managed_real_wrapper_admits_saved_modes_and_preserves_network_overrides` adds a saved `mirror` mode:
    - an empty override over it gives `setup required: provider sessions`;
    - no override, or `unrestricted`, reaches the first engine query, with an endpoint only for the restricted saved mode.
  - The invalid-mode message is `must be offline, mirror, provider, or unrestricted`.
  - Found while verifying: in `tests/test_wrapper.py`, `tail()` returns the Codex command after the relay. In provider mode the relay of `sandbox-ref-37` takes its mirror switch, `--mirror-with-provider`, before the command. The helper skips a leading `--mirror-with-provider` or `--mirror-only`, so the four provider cases compare Codex's arguments again.

  Verify that `tests.test_setup_wrapper` and `tests.test_wrapper` pass in the `localhost/docgen:1.0.0` sweep and in the Rocky Linux 9 sweep of 4.1.
- [x] 2.5 Extend the `--shared` list of `tests/run-runtime.sh` with `test_dependency_mirror` and `test_mirror_profiles` (D3).

  Verify:
  - `bash -n tests/run-runtime.sh` passes;
  - a one-line check shows that the list equals the `tests/test_*.py` modules of `SHARED_TESTS` in `tests/test_alignment.py`, without `test_setup`;
  - the dry run still prints `--shared` first.

## 3. Codex's documentation and parity row

- [x] 3.1 Update `README.md`, `docs/setup.md` and `AGENTS.md` from the reference's mirror text, with Codex's names (D5).
  - **Mirror:**
    - `mirror` mode, and `/mirror/` beside CONNECT in `provider` mode;
    - `--container-mirror`, with the `rocky9` and `al2023` catalog, custom profiles and Windows drive paths;
    - `.sandbox-mirrors.json` and the DNF, Maven, PyPI, npm, Cargo and Go settings;
    - the request-visibility notice.
  - **Image refresh:** the `MUX_PROTOCOL` 2 and `abi3-seccomp-mux-v2` refresh guidance.
  - **Lists:**
    - the three relay inputs at `README.md:209,217-218`;
    - in `AGENTS.md`:
      - the shared tests, with `test_dependency_mirror.py` and `test_mirror_profiles.py`;
      - the mirror files of `network/` and `setup/`;
      - the mode lists in the commands and the restricted-mode paragraph.

  Codex's provider default, OpenAI profiles and `CODEX_YOLO` stay.

  Verify:
  - `grep -n "two relay inputs\|offline/provider/unrestricted" README.md AGENTS.md` finds nothing;
  - no `SANDBOX_CONTAINER_` or Claude name appears in the new text;
  - `git diff --check` passes.
- [x] 3.2 Update `docs/network-contract.md` (D5).
  - The relay-input row names `network/revisions.py`.
  - Add the dependency mirror contract section from `sandbox-container`, with Codex's names.
  - In the parity table:
    - Codex's "Implementation" cell names the dependency mirror;
    - its "Real enforcement" cell gains the `sandbox-ref-37` working-session entry, beside the earlier ones;
    - copy the reference row from `sandbox-container`.

  Verify:
  - every table row has the header's number of cells;
  - the reference row is identical to `sandbox-container`'s;
  - the other rows are unchanged.

## 4. Checks and record

- [x] 4.1 Run every check the working session supports (D6).
  - **Host Python 3.11:** `python3 -B -m unittest tests.test_reference_copy tests.test_alignment tests.test_image_pins tests.test_dependency_mirror tests.test_mirror_profiles -v`, with `SANDBOX_TEST_TMPDIR=$S`.
  - **`localhost/docgen:1.0.0` (Python 3.12):** `python3 -B -m unittest discover -s tests`. The runtime suites skip without opt-in.
  - **Rocky Linux 9 `c7307cfbcff9` (Python 3.9):**
    - `test_mirror_profiles` and `test_dependency_mirror`, without the npm cases if Node is missing;
    - `test_setup`, `test_setup_wrapper`, `test_wrapper`, `test_toolchains`, `test_engine` and `test_image_pins`.
  - **Static checks:**
    - `bash -n codex-container.sh launcher/core.sh agent/launcher.sh tests/run-runtime.sh`;
    - `python3 -B -m py_compile` on the changed test modules;
    - `git diff --check`;
    - `openspec validate adopt-sandbox-ref-37 --strict`.
  - **Scratch archive:** in a copy of `openspec/` outside the repositories, run `openspec archive adopt-sandbox-ref-37 --yes`, then `openspec validate --specs --strict`.

  Verify:
  - there are no failures caused by this change. Any environmental failure also occurs on `main` with the same cause;
  - the archive merges `+14, ~22, -0`, and all 13 specs pass;
  - the strict warnings stay as many as on `main`.

  Found while verifying: on Python 3.9, `test_dependency_mirror.ConfinedTransportTests` cannot run. It drives the relay and the mux, and the mux's `asyncio.timeout` needs Python 3.11 (`network/mux.py` uses it on `main` too). The readiness wait times out, and Python 3.9's executor shutdown then waits without bound for the thread blocked on the readiness pipe. The Rocky Linux 9 sweep therefore runs the reference's four classes, `RequestTests`, `UpstreamTests`, `VerifiedUpstreamTests` and `CacheTests`. `ConfinedTransportTests` passes on the host and in `localhost/docgen:1.0.0`.
- [x] 4.2 Record the adoption in `docs/validation.md`, from the tool's template. The record holds:
  - one row per check of 4.1, with counts and environmental skips;
  - the checks unavailable in the session, with their reasons;
  - the reference's `ref-37` evidence;
  - the follow-up below, each entry pending.

  Then remove `$S` and the scratch copies. Verify that `git diff --check` passes and `git status` shows only the intended files.

## Follow-up after closure

- On WSL or the native Linux host, after refreshing the images with `codex-container --container-setup`, from `sandbox-container`, run `bash tools/adoption-run.sh /mnt/d/Workspace/sandboxes/codex-container sandbox-ref-36 sandbox-ref-37`. On a native clone, use its own path.
- On WSL and on native Rocky Linux 9, from `sandbox-container`, run `bash tools/mirror-validate.sh ../codex-container`, provider and `/mirror/` coexistence included.
- From `sandbox-container`, run `bash tools/shellcheck.sh ../codex-container` and `bash tools/powershell.sh ../codex-container` on a host with the tool images.
- On a Windows host, after `.\codex-container.ps1 --container-setup` with image refresh, from `sandbox-container`:
  - run `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>` on Windows PowerShell 5.1;
  - run `.\tools\mirror-validate.ps1 -Checkout <the Windows checkout>` on Windows PowerShell 5.1 and PowerShell 7.
- Record each result in `docs/validation.md` in place of its pending entry. A defect found there opens a new change.

## Workflow follow-up

- Archive with spec sync: it creates `dependency-mirror` and updates six capabilities. Then commit on `adopt-sandbox-ref-37` and merge into `main`.
- Copy Codex's parity row into `sandbox-container`, `antigravity-container`, `opencode-container` and `pi-container`, one commit on `main` each. For `claude-container`, copy it after Claude's own adoption merges.
- The user pushes `main` and the branch.
