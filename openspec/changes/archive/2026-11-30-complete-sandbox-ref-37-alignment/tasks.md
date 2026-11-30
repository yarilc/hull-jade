# Tasks

Every check below runs in the working session. A check the session cannot run, or one that fails because of the session's environment, is recorded in `docs/validation.md` with its reason and moves to the follow-up.

Host unit tests use `SANDBOX_TEST_TMPDIR` on a new workspace directory. Container sweeps run offline, with the checkout mounted at its own path and a private executable `tmpfs` (`mode=0700`) as `SANDBOX_TEST_TMPDIR` and `HOME`.

## 1. Hash the relay revision module

- [x] 1.1 Add an `agent_build_args` hook to `agent/launcher.sh` (D1).
  - The hook returns no build argument and `agent_build_inputs=(network/revisions.py)`.
  - A comment says why: the runtime image copies the module, and the shared core's fixed list does not hash it.

  Verify:
  - `bash -n agent/launcher.sh` passes;
  - `tests.test_alignment` passes.
- [x] 1.2 Update `tests/test_wrapper.py`.
  - `FAKE_LABEL_HASH` uses `build_inputs_hash(ROOT, ('network/revisions.py',))`.
  - A new case, `test_revision_input_change_requires_runtime_image_rebuild`:
    - a synthetic installation launches once;
    - after a byte is appended to its `network/revisions.py`, the launch exits 1;
    - the error contains `is stale for the current build inputs` and `--container-build`;
    - no `create`, `build` or `pull` call happens.
  - With the hook removed in a scratch copy, the new case fails.

## 2. Cover `mirror` in Codex's wrapper tests

- [x] 2.1 Add `run_mirror` to `RestrictedTests` (D2).
  - It sets `mirror` mode, the private runtime directory and an immutable egress image.
  - It sets no provider profile or policy.
- [x] 2.2 Add `test_mirror_protected_arguments_without_provider_overrides`:
  - the relay's `--mirror-only` switch precedes Codex;
  - the command is `codex`, `RESTRICTED`, the bypass when enabled, then the user arguments;
  - there are no `PROVIDER_ONLY` overrides;
  - there is no `OPENAI_API_KEY`, even with the host variable set.
- [x] 2.3 `test_restricted_shell_receives_no_codex_arguments` also runs `run_mirror`. The class docstring names the restricted sessions.

  Verify that `tests.test_wrapper` passes in the `localhost/docgen:1.0.0` sweep and in the Rocky Linux 9 sweep. On the host, the drvfs workspace refuses `chmod`, as recorded in earlier adoptions.

## 3. Specifications and documentation

- [x] 3.1 In `openspec/specs/network-egress/spec.md`, the purpose names the read-only dependency mirror mode among the operator's choices (D3).
- [x] 3.2 Update the documentation.
  - **`README.md`:**
    - the `build-inputs-hash` paragraph lists `network/revisions.py`;
    - the shared-files paragraph names four hooks, the build input among them;
    - it names `mirror` among the sessions with the protected arguments.
  - **`AGENTS.md`:** the agent part holds four hooks, the build input among them.

  Verify:
  - `grep -n "three hooks\|in offline and provider sessions" README.md AGENTS.md` finds nothing;
  - `git diff --check` passes.

## 4. Checks and record

- [x] 4.1 Run the checks the working session supports.
  - **Host:** `test_alignment`, `test_reference_copy` and `test_image_pins`, from `tests/`.
  - **`localhost/docgen:1.0.0`:** `test_wrapper`, `test_launcher` and `test_setup_wrapper`.
  - **Rocky Linux 9 `c7307cfbcff9`:** `test_wrapper` and `test_setup_wrapper`.
  - **Static checks:**
    - `bash -n codex-container.sh agent/launcher.sh launcher/core.sh`;
    - `git diff --check`;
    - `openspec validate complete-sandbox-ref-37-alignment --strict`.
  - **Scratch archive:** in a copy of `openspec/` outside the repositories, run `openspec archive complete-sandbox-ref-37-alignment --yes`, then `openspec validate --specs`.

  Verify:
  - the archive merges `+0, ~9, -0` and all 13 specs pass;
  - the strict warnings stay as many as on `main`.
- [x] 4.2 Record the change in `docs/validation.md`: the results, the environmental limits, and the follow-up as pending. Then remove the scratch directories.

## Follow-up after closure

- On WSL or the native Linux host, after `codex-container --container-setup` with image refresh, from `sandbox-container`, run `bash tools/adoption-run.sh /mnt/d/Workspace/sandboxes/codex-container sandbox-ref-36 sandbox-ref-37`. The runtime image is then built with the revision input in its label.
