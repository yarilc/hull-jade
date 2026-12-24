# Validation record

## Adoption of `hull-ref-23`: 2026-12-24

**Adopted.** `hull-core` tag `hull-ref-23`, commit `b9ec8a27b70bf455a633b19f6da928484fff8e1b`, from `hull-ref-22`. The [reference validation](https://github.com/yarilc/hull-core/blob/b9ec8a27b70bf455a633b19f6da928484fff8e1b/docs/validation.md#tag-hull-ref-23-2026-12-24) holds the reference's checks. The adoption checklist used map SHA-256 `cb047a9eefdcef2cdc775d60e9a3c0f0b225b730ad78e720bc8b85a438baa66b`.

`tools/propagate.py --apply` modified seven shared files — `launcher/engine/containers.conf`, `tests/fake_podman.py`, `tests/test_alignment.py`, `tests/test_engine.py`, `tests/test_guard.py`, `tests/test_launcher.py`, `tests/windows/shim_tests.ps1` — and added `tests/common_runtime_cases.py`, `tests/engine_runtime_cases.py`, `tests/spec_alignment.py` and `tests/systemd-sample.{aarch64,x86_64}.Containerfile`. It re-rendered `README.md`, `docs/security.md` and `docs/toolchains.md`, moved the `tests/test_reference_copy.py` manifest and the tag and commit references in `AGENTS.md`, `README.md`, `docs/setup.md` and `docs/network-contract.md`, and wrote `openspec/reference-requirements.json` for `hull-ref-23`.

**Review audit.** All 14 `review:` lines were checked and are references in prose or fixture code, not hand-written lists of `tests/` files: `AGENTS.md:103,120,190,323`; `agent/launcher.sh:2`; `docs/network-contract.md:32,34,154`; `tests/test_network_runtime.py:285,313`; `tests/test_setup_wrapper.py:7`; `tests/test_wrapper.py:4,21,131`. No review line needed an edit.

**Wrapper edits.**

- `tests/test_runtime.py`: removed the wrapper's own `SessionEngineTests`, the helpers and Alpine sample pins used only by it, and every `RuntimeTests` case marked `dropped` for `hull-jade` in `docs/launcher-test-map.md#runtime-cases` (15 cases: `test_nonterminal_input_exit_status_and_pty`, `test_pseudo_terminals_and_device_masks`, `test_concurrent_reservation_with_stopped_container`, `test_signal_delivery_owned_cleanup_and_stubborn_process`, `test_tmpfs_capacities_noexec_and_exhaustion`, `test_image_and_mount_boundaries`, `test_state_and_all_ephemeral_locations`, `test_real_worktrees`, `test_containerized_caller_with_remapped_socket`, `test_effective_hardening_and_budgets`, `test_process_rlimit_counts_per_container`, `test_session_lifetime_limit_and_early_exit`, `test_sensitive_workspace_refused_before_engine`, `test_toolchain_library_sources_environment_and_read_only_mount`, `test_toolchain_library_can_be_omitted`). Kept the two `kept` cases `test_build_context_excludes_sensitive_and_unknown_inputs` and `test_tools_and_codex_sandbox_without_capabilities` (with its `nano`, `EDITOR`/`VISUAL`, `/etc/nanorc`, `UID`, `bwrap` and `codex sandbox` checks). Added the two shared imports on their own lines:
  `from engine_runtime_cases import SessionEngineTests` and
  `from common_runtime_cases import CommonRuntimeTests`.
- `tests/run-runtime.sh`: replaced the single sample line with the loop forwarding `HULL_TEST_ENGINE_SAMPLE` and `HULL_TEST_SYSTEMD_SAMPLE` when set, keeping `"${sample_environment[@]}"` in `podman run`.
- `CHANGELOG.md`: added the `hull-ref-23` adoption bullet under `### Changed`, keeping the existing `hull-ref-21` note and all existing entries including **Terminal editor**, and the two `hull-ref-23` Fixed entries: **Nested task limits** and **Image tools in the security guide**.

**Specs.** By rule D4 of `define-two-cycle-process`, `align-nested-task-limit` was transcribed into `openspec/specs/session-container-engine/spec.md` with no wrapper OpenSpec change: added the two verbatim requirements `Nested engine defaults and PID-namespace-safe reconciliation` (2 scenarios) and `Nested containers have no default task limit` (3 scenarios). `tests.test_alignment` reports no spec departures and no stale exceptions against `openspec/reference-requirements.json`.

**Session.** Linux `aarch64`, kernel `7.2.11-300.fc45.aarch64`, host Python 3.11.2, workspace on `virtiofs`, rootless Podman server 6.2.1 with client 4.3.1 over TCP (`CONTAINER_HOST=tcp://127.0.0.1:2375`), without registry access. Subagents on a cheaper, faster model ran prepared scripts with short private `TMPDIR` and `HULL_TEST_TMPDIR` directories under the scratch directory; reports were checked against the logs.

| Check | Result |
| --- | --- |
| Post-edit migration and requirement check | `migration_notes()` returned 0 lines; `tests.test_alignment` passed with the spec alignment check green (included in the checklist run below). |
| `HULL_TEST_TMPDIR=<private directory> python3 -B -m unittest -v tests.test_reference_copy tests.test_alignment tests.test_agent_profile tests.test_image_pins` | Passed: 96 tests, OK. |
| Beyond the checklist: `python3 -B -m unittest -v tests.test_setup_wrapper tests.test_release_packaging` | Passed: 42 tests, OK. |
| Isolated runtime discovery: `python3 -I -m unittest discover -s tests -p test_runtime.py` | Passed: 37 tests skipped (25 `CommonRuntimeTests`, 10 `SessionEngineTests`, 2 `RuntimeTests`). |
| `openspec validate --specs` | Passed: 23 specs, 0 failed. |
| Reference renderer: `python3 -I ../hull-core/tools/render_docs.py --check --target . --tag hull-ref-23` | Passed. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| `bash -n tests/run-runtime.sh` | Passed. |
| Compilation, host and Python 3.9 | `COMPILE_OK` on host `python3 -I` and in cached Rocky Linux 9 image `459155a169a0` with `--interactive --network=none --read-only` for `tests/test_runtime.py`. |
| `--wrapper` mode | Passed in a scratch copy of `tests/run-runtime.sh` using `--user 1000:1000` and `project_root` set to the checkout: 14 tests, OK. |
| Safe runtime subset | In the same scratch runner, 21 tests: 19 passed, 1 skipped (`test_profile_cache_and_scratch_directories`: `the profile declares no cache_dirs or scratch_dirs`), 1 failed for the session's reason: `test_tools_and_codex_sandbox_without_capabilities` printed `bwrap: Can't mount proc on /proc: Operation not permitted`; its other markers (`OPENSPEC_ABSENT`, `NANO_OK`, `EDITOR_OK`, `NANORC_OK`, `CODEX_SANDBOX_RAN`, `CODEX_SANDBOX_WRITE_DENIED`, `UID=1000`) passed. `test_build_context_excludes_sensitive_and_unknown_inputs` passed. The running-container monitor stayed at 2 or fewer. |
| Runtime and engine modes unavailable | `SessionEngineTests` (10 cases) need `localhost/hull-jade-engine:latest`; `localhost/hull-jade-engine:latest`, `localhost/hull-jade-guard-toolchain:development` and `quay.io/podman/stable` are absent (`podman image exists` exit 1), the session has no registry access, and it cannot start a nested engine (`newuidmap`). The six `CommonRuntimeTests` cases that need three containers or a Unix launch service (`test_process_rlimit_counts_per_container`, `test_toolchain_library_sources_environment_and_read_only_mount`, `test_exit_code_and_concurrent_sessions`, `test_bounded_signal_shutdown_preserves_other_session`, `test_concurrent_reservation_with_stopped_container`, `test_containerized_caller_with_remapped_socket`) were not run; `--qualification`, `--network` and the full default mode are pending host runs. |
| CI-equivalent packaging dry-run at Commit 1 `34ae5fbeb5a582863657529a296fb4aeab32346b` | Passed with `--source-repository yarilc/hull-jade`, `--source-revision 34ae5fbeb5a582863657529a296fb4aeab32346b`, `SOURCE_DATE_EPOCH=1798145681`. `sha256sum -c SHA256SUMS`: both archives OK. `--verify-archives`: `Verified hull-jade-v1.2.0.tar.gz and hull-jade-v1.2.0.zip (90 files): identical trees, manifest complete, --hull-version and --hull-help passed`. Temporary archives were removed. |
| `git diff --check main HEAD` | Passed. |
| `python3 -I .github/scripts/privacy.py check --ref refs/heads/adopt-hull-ref-23` | Passed. |

Follow-up after closure:

- On WSL or the macOS Podman Machine, from `hull-core`, at the next product release: `bash tools/adoption-run.sh ../hull-jade hull-ref-15 <new reference>` (pending). It runs the runner modes in full, including the modes unavailable here.
- On a Windows host, from `hull-core`: `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>`, on Windows PowerShell 5.1 (pending).
- Check hosted CI after the operator pushes the merge.

## Change: `polish-align-wrapper-specs-followups` (2026-12-24)

**Edit.** `openspec/specs/container-session/spec.md` line 9 renames the
requirement title "Case-insensitive YOLO environment values" to "Codex YOLO
flag"; text and scenarios are unchanged. Fix commit: `9b03272` on
`polish-align-wrapper-specs-followups`.

**Session.** Linux `aarch64`, kernel `7.2.11-300.fc45.aarch64`, host Python
3.11.2, workspace on `virtiofs`, rootless Podman server 6.2.1 with client 4.3.1
(`cgroupfs`) over TCP (`CONTAINER_HOST=tcp://127.0.0.1:2375`). The alignment
module ran through a prepared script; its log was read directly.

| Check | Result |
| --- | --- |
| `git diff 27292a0 HEAD` | One line changed in `openspec/specs/container-session/spec.md`. |
| `openspec validate --specs` | Passed: 23 specs, 0 failed. |
| `openspec validate container-session --type spec --strict` | Passed: specification is valid. |
| `tests.test_alignment` | Passed: 30 tests, OK. |
| `git grep -n "Case-insensitive YOLO environment values" -- openspec/specs` | No matches in current specs (historical archives unchanged). |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| `git diff --check 27292a0 HEAD` | Passed. |
| `python3 -I .github/scripts/privacy.py check --ref refs/heads/polish-align-wrapper-specs-followups` | Passed. |

**Follow-up.** At the wrapper's `hull-ref-23` adoption, its checklist renders
the new `docs/security.md` text; the wrapper's rendered guide stays untouched
in this change.

## Change: `fix-wrapper-netlog-runtime-cleanup` (2026-12-24)

**Cause.** Since `hull-ref-13`, a provider session keeps its traffic log under
`<runtime>/netlog/<project key>/` after shutdown. The stale cleanup assertions
in this wrapper listed `self.runtime.iterdir()` directly, so they failed even
when session cleanup was correct (design D1, D2). This change adds `hull-core`'s
unchanged `NetworkRuntime.sessions()` helper right after `assert_success()` and
uses `list(self.sessions())` at the affected sites.

**Edited sites.** `NetworkRuntime.sessions()` was added. `list(self.runtime.iterdir())`
became `list(self.sessions())` in
`NetworkRuntime.test_provider_uses_real_proxy_and_cleans_resources` (lines 411 and
425 at base) and
`NetworkRuntime.test_cli_permission_modes_api_key_and_optional_controls_both_state_modes`
(line 512 at base). Assertion methods and messages are unchanged. Fix commit:
`6ed3718` on `fix-wrapper-netlog-runtime-cleanup`.

**Session.** Linux `aarch64`, kernel `7.2.11-300.fc45.aarch64`, host Python
3.11.2, workspace on `virtiofs`, rootless Podman server 6.2.1 with client 4.3.1
(`cgroupfs`) over TCP (`CONTAINER_HOST=tcp://127.0.0.1:2375`).

| Check | Result |
| --- | --- |
| Source check, base control (`9124c58`) | Passed: 3 `self.runtime.iterdir()` calls outside `sessions()` (2 in `test_provider_uses_real_proxy_and_cleans_resources`, 1 in `test_cli_permission_modes_api_key_and_optional_controls_both_state_modes`); 0 inside, 0 `self.sessions()` calls. |
| Source check, branch | Passed: 0 calls outside `sessions()`, 1 inside; 3 `self.sessions()` calls in the same two methods; `ast.dump()` parity with `hull-core` `9c7fb93` is `True`; `git grep -nF "runtime.iterdir()"` prints one line, inside `sessions()`. |
| Synthetic `sessions()` check (D4) | Passed: 6 cases (empty runtime; only `netlog/<64 hex>/`; `netlog` plus `session.abcdef123456`; only `netlog-old`; two fresh calls equal; control sees `netlog`). Before the edit it failed naming the missing `sessions` attribute. |
| Compilation, host | Passed: five edited files compiled in memory with `compile(source, path, 'exec')`; `COMPILE_OK 5`. |
| Compilation, Python 3.9 | Passed: `COMPILE_OK 5` in cached Rocky Linux 9 image `459155a169a0` (Python 3.9.25), `--network=none --read-only`, files mounted read-only. |
| Host unit modules | Passed: `tests.test_reference_copy`, `tests.test_alignment`, `tests.test_agent_profile` ran 62 tests, OK. |
| `tests.test_network_runtime` on host | Passed: 10 tests, OK (skipped=9); `test_checkout_installation_holds_every_qualified_file` passed and every `NetworkRuntime` case was skipped with `requires real rootless engine`. |
| Hygiene | Passed: `python3 -I ../hull-core/tools/legacy-names.py .`, `git diff --check 9124c58 HEAD`, and `python3 -I .github/scripts/privacy.py check --ref refs/heads/fix-wrapper-netlog-runtime-cleanup`. |

**Unavailable in the session.** `test_provider_uses_real_proxy_and_cleans_resources`
and `test_cli_permission_modes_api_key_and_optional_controls_both_state_modes`
were not run: each needs three containers at once (runner, proxy and agent) and
the wrapper's runtime, proxy and guard toolchain images, which the session
engine lacks (design D6). Their full `bash tests/run-runtime.sh --network` run
stays pending through `tools/adoption-run.sh` on WSL or the macOS Podman Machine
at the next product release.

## Change: add-jade-nano-editor (2026-12-24)

**Implementation.** `Containerfile` installs `nano` between `less` and `patch` and appends
`echo 'unset historylog' >> /etc/nanorc` after the bootstrap CA cleanup. The base digest,
Codex version, build secret, HTTPS bootstrap and cleanup are unchanged. No `EDITOR` or
`VISUAL` image variable was added. `tests/test_image_pins.py` now checks the full common
toolset plus Bubblewrap, Python 3 and nano, and requires the nanorc directive after the
install in the same step. Its `missing nano package` and `missing nanorc line` mutations
both name the missing item. `tests/test_runtime.py` checks nano, the editor variables, the
effective last historylog directive and the mapped UID. The terminal-editor exception was
removed; the main specs were not edited.

**Environment.** Linux `aarch64`, kernel `7.2.11-300.fc45.aarch64`, Python 3.11.2, with the
workspace on `virtiofs`. The session used rootless Podman 6.2.1 through client 4.3.1. The
runtime modes shared that engine and ran serially, with at most two containers at once. The
independent unit and compatibility checks ran in parallel subagents with separate scripts
and logs; every log was read. The runtime runner was a scratch copy using `1000:1000` and the
checkout as its project root.

**Image evidence.** The base was pulled as
`docker.io/library/node:24-bookworm-slim@sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202`.
`podman build --pull=never --format docker` used the `build-ca` secret and produced image
`9a74d0539e9aa4afd3d3a747e6da5b386e8bd7ef8db99bb85bc7788a41b55212`. Its
`build-inputs-hash` label matched the launcher input hash
`422376385eade58e1ff46cee2cc9e59041c853560f273e7b11125133109d2357`.
The requested smoke command printed:

```text
 GNU nano, version 7.2
 (C) 2023 the Free Software Foundation and various contributors
 Compiled options: --disable-libmagic --enable-utf8
66:set historylog
332:unset historylog
```

**Passed checks.**

| Check | Evidence |
| --- | --- |
| `python3 -B -m unittest -v tests.test_image_pins` | 9 tests passed; both new mutation cases were present and passed. |
| Hadolint on `main` and the branch | Both reported only the existing `DL3008` warning at line 17; the branch added no finding. Image `docker.io/hadolint/hadolint:latest-alpine`, digests `sha256:4bddb3dfc0f5183dfd32ddd0d63b4371a472b1845dd967aef63bc2cd7a89a480` and `sha256:f35ea216b6d076f9d0898e0861c03b939573dda627084a202c9e981665e84e51`. |
| `python3 -B -m py_compile tests/test_runtime.py` | Passed. |
| Default runtime, excluding the editor case and four cases that need a third container | 12 tests passed, none skipped. |
| `bash tests/run-runtime.sh --wrapper` through the scratch runner | 14 tests passed, none skipped. |
| Credential-free unit compatibility command | 71 tests passed: `test_image_pins`, `test_reference_copy`, `test_alignment` and `test_agent_profile`. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed with no findings. |
| `python3 -I tools/update-check.py inventory` from `hull-core` | Passed; no inventory gaps and no differing copies. |
| Reference renderer from a disposable `hull-ref-22` clone | `render_docs.py --check --target ../../../hull-jade --tag hull-ref-22` passed. The rendered documents and `agent/readme-notes.md` stayed unchanged. |
| OpenSpec | `openspec validate add-jade-nano-editor --strict` and `openspec validate runtime-image --type spec --strict` passed; `openspec validate --specs` reported 23 passed and 0 failed. |
| `git diff --check main...HEAD` | Passed. The branch touches only the approved recipe, own tests, exception, changelog, change artifacts and this record. |

`python3 -I tools/propagate.py ../hull-jade hull-ref-22 HEAD` from `hull-core` exited 0 with
`requirement work: 3`: the two expected `session-container-engine` `range` items and
`runtime-image: A terminal editor is available in the runtime image: missing (before)`.
The last item is transient and expected until the Coordinator syncs the delta at archive
time; it is not a defect in this branch.

**Markdownlint.** `docker.io/davidanson/markdownlint-cli2:latest` (digests
`sha256:25066cbc1718f3c1cad29a02a1427fcad72da00db2ab9b6d637de0eea18f3961` and
`sha256:b08223e17462fa15145e5ec429cd965cda4f9bc006ead6cd4dacc7de1a4edb06`) linted
`CHANGELOG.md`, `docs/validation.md` and every change artifact. The full run reported the
accepted MD013 long lines and the legacy documents' existing MD024, MD032, MD033, MD038
and MD012 findings. A focused run over this new record and the change artifacts reported
only 139 MD013 long-line findings and no other rule.

**Failed or unavailable for session reasons, not passed.**

- The baseline editor case and the extended case both stopped at `BWRAP_OK` because bare
  Bubblewrap printed `bwrap: Can't mount proc on /proc: Operation not permitted`, the known
  refusal of a new proc mount in this nested session engine. Before the test edit, the other
  existing markers were present. After it, `OPENSPEC_ABSENT`, `NANO_OK`, `EDITOR_OK`,
  `NANORC_OK`, `UID=1000`, `CODEX_SANDBOX_RAN` and `CODEX_SANDBOX_WRITE_DENIED` were all
  present. The nano assertions therefore passed; the case as a whole remains failed for the
  session's pre-existing Bubblewrap reason.
- `SessionEngineTests` (4 cases) was unavailable: the session engine cannot start a nested
  engine (`newuidmap`).
- `test_concurrent_reservation_with_stopped_container`,
  `test_containerized_caller_with_remapped_socket`,
  `test_process_rlimit_counts_per_container` and
  `test_toolchain_library_sources_environment_and_read_only_mount` were not run because each
  needs a third container at once.

**Maintenance.** Existing installations rebuild with
`HULL_JADE_MAINTENANCE=1 ./hull-jade.sh --hull-build`, then rerun
`./hull-jade.sh --hull-setup` or `./hull-jade.sh --hull-qualify`.

Follow-up after closure:

- After the Coordinator's merge and the user's push, check hosted CI on the exact commit.
- At the next product release's host runs, run the default runtime mode and `--wrapper` in
  full on WSL and on the macOS Podman Machine, including `SessionEngineTests` and the cases
  that needed a third container here. Record the results in the release record.
- After rebuilding an installed release on the Mac and on Windows, open a session and run
  `git commit` without `-m` in a disposable repository. Confirm that nano opens and that no
  history-directory warning appears.

### Archive (2026-12-24)

Verification with `openspec-verify-change` found no critical issue and no warning (16/16
tasks complete, 1/1 requirement and scenario covered, all design decisions followed). Two
parallel verification subagents on a cheaper, faster model re-ran the 71-test
credential-free compatibility suite (`tests.test_image_pins`, `tests.test_reference_copy`,
`tests.test_alignment`, `tests.test_agent_profile`), `py_compile`, `legacy-names.py`,
`git diff --check`, `openspec validate`, `privacy.py check`, `propagate.py` and
`update-check.py inventory`; both logs were read directly and passed. The normalized
requirement digest matched `hull-core` (`7e215bda…`).

The `runtime-image` delta ("A terminal editor is available in the runtime image") was
synced into `openspec/specs/runtime-image/spec.md`, and the change moved to
`openspec/changes/archive/2026-12-24-add-jade-nano-editor/` (`b5a5905`). Post-sync checks
passed: `openspec list --json` returned no active changes; `openspec validate
runtime-image --type spec --strict` passed; `openspec validate --specs` passed 23 of 23;
`python3 -I tools/propagate.py ../hull-jade hull-ref-22 HEAD` from `hull-core` reported
`requirement work: 2` (only the two `range` items of `align-nested-task-limit`); and
`spec_alignment.compare_checkout` against `hull-core` `HEAD` reported only those two
`session-container-engine` `missing` departures with no stale, unknown, unneeded or
`omitted-present` exceptions.

## Spec alignment with the reference (2026-12-23)

**Change:** `align-wrapper-specs` in `hull-core`.

**Plan counts.** Before: 199 `before` items (100 different, 52 missing, 40 extra, 7 missing capabilities) and 2 `range` items. After: no `before` items and only the two `range` items of `align-nested-task-limit` (`session-container-engine` "Nested containers have no default task limit" and "Nested engine defaults and PID-namespace-safe reconciliation").

**Capabilities created:** container-launcher, egress-traffic-log, persistent-state, project-egress-acl, provider-mode-guidance, toolchain-state and wrapper-help.

**Exceptions (`openspec/reference-exceptions.json`):**
- `container-launcher` "Offline is the default runtime mode" - `omitted`: Codex declares authentication methods, so the shared rule defaults to provider mode and `Runtime modes with an offline default` states it.
- `network-egress` "Destination-binding acceptance evidence" - `omitted`: The requirement states the reference repository's acceptance evidence; wrapper adoptions carry their own validation records.
- `persistent-state` "Explicit isolated application home" - `variant`: The wrapper's native configuration directory is `.codex` and its configuration variable is `CODEX_HOME`; its requirement text names them.
- `persistent-state` "Private credential directories" - `variant`: The wrapper's native configuration directory is `.codex` and its configuration variable is `CODEX_HOME`; its requirement text names them.
- `persistent-state` "Resolved state paths and isolation scope" - `variant`: The wrapper's native configuration directory is `.codex` and its configuration variable is `CODEX_HOME`; its requirement text names them.
- `persistent-state` "Shared state by default" - `variant`: The wrapper's native configuration directory is `.codex` and its configuration variable is `CODEX_HOME`; its requirement text names them.
- `runtime-image` "The runtime image starts Bash" - `omitted`: The Codex runtime image starts the agent CLI.

**Extras moved:** `network-egress` "Codex native sandbox under the outer boundary" to `container-session`; `network-egress` "Separate OpenAI authentication profiles" to `container-session`; `shared-launcher` "Protected Codex arguments by mode" to `container-session`.

**Extras deleted or replaced by the reference text:** `container-isolation` "Bounded noexec temporary storage"; `container-isolation` "Document persistent state protection"; `container-isolation` "Document temporary storage boundaries"; `container-isolation` "Explicit isolated application home"; `container-isolation` "Hardening controls are documented"; `container-isolation` "Isolated home privacy"; `container-isolation` "Isolated state does not overlap the workspace"; `container-isolation` "Preserve writable persistent mounts"; `container-isolation` "Private persistent state directory"; `container-isolation` "Read-only image filesystem in all session modes"; `container-isolation` "Read-only state"; `container-isolation` "Sessions drop all capabilities and privilege gains"; `container-isolation` "Sessions have explicit resource budgets"; `container-isolation` "Sessions receive no Podman socket"; `container-isolation` "Writable ephemeral runtime locations"; `network-egress` "Guard runtime test uses the wrapper's native home"; `network-egress` "Launcher files are protected restricted inputs"; `network-egress` "Mandatory TLS server-name binding"; `network-egress` "Operator-selected runtime modes"; `runtime-image` "Build automatically only for a missing image"; `runtime-image` "Document image and build-context policy"; `runtime-image` "Exclude repository content from build inputs by default"; `runtime-image` "Image working directory exists in the image"; `runtime-image` "Pinned CLI matches the tested policy version"; `runtime-image` "Preserve explicit image selection and builds"; `runtime-image` "Proxy image acquisition requires maintenance and a digest"; `runtime-image` "Restricted sessions use an immutable runtime image identity"; `runtime-image` "Version updates follow explicit maintenance"; `shared-launcher` "Codex agent launcher part"; `shared-launcher` "Codex launcher tests cover only Codex's part"; `shared-launcher` "Guest storage in the shared core"; `shared-launcher` "Launcher runs on the shared core"; `workspace-mounts` "Document mount scope and limitations"; `workspace-mounts` "Explicit parent-directory workspace mount"; `workspace-mounts` "Preserve launch context and absolute paths"; `workspace-mounts` "Workspace-only access by default"; `workspace-mounts` "Wrapper argument compatibility".

**Copies removed from own capabilities:** `container-session` "Optional session lifetime limit"; `container-session` "Restricted launches require current local qualification"; `container-session` "Consistent restricted prerequisite decisions"; `container-session` "Qualification binds agent hardening settings"; `container-session` "Unenforced budgets are announced"; `container-session` "Extra variables forwarded by name"; `container-session` "Verified launch engine"; `container-session` "Leftover delegation opt-in is refused"; `container-session` "A released name is created once more".

**Defects found:** None.

**Checks:**
- `python3 -I tools/propagate.py ../hull-jade hull-ref-22 HEAD` from `hull-core`: 2 requirement work items, both `range`; exit 0.
- `openspec validate --specs` in `hull-jade`: 23 passed, 0 failed.
- `git diff --check`, `python3 -I ../hull-core/tools/legacy-names.py .` and a title search for the renamed titles outside `openspec/changes/archive/`: passed. The shared `tests/windows/shim_tests.ps1` keeps the pre-`hull-ref-23` test labels until the adoption.
- `python3 -I .github/scripts/privacy.py check --ref refs/heads/align-wrapper-specs`: passed.

No runner mode covers these specification and document changes.

### Fixes after verification (2026-12-24)

**Housekeeping.** Branch `align-wrapper-specs-fixes` from `main`. Product specs take the reference texts of group 10: "Transparent invocation and terminal handling", the renamed "Runtime modes with a profile default", and the seven requirements added to `container-launcher`, `network-egress` and `shared-launcher` ("Approval bypass preference validation", "Launch verification boundaries are documented", "Workspace-index container names", "Owned container identity evidence", "Interrupted creation reconciliation", "Agent session settings win over toolchain variables" and "Other provider upstreams need named profiles").

**Own-capability decisions.**
- **Removed restatements:** `container-session` "Reserve session names atomically" (`container-launcher/Owned container lifecycle`, `A released name is created once more`, `Workspace-index container names`); "Restrict cleanup to the owned container" (`Owned container lifecycle`, `Bounded session shutdown`, `Owned container identity evidence`); "Forward handled signals with bounded shutdown" (`Bounded session shutdown`, `Signals reach the session once`); "Preserve session exit status" (`Owned container lifecycle`, `Bounded session shutdown`); "Select terminal mode from caller streams" (`Transparent invocation and terminal handling`); "Document session behavior" (`Transparent invocation and terminal handling`, `Shutdown prerequisite and user guidance`, `First-user setup and migration guidance`); "Explicit network mode admission" (`network-egress/Runtime modes with a profile default`, `container-launcher/Missing offline installation directs to setup`); "Name collisions are confirmed by ownership" (`Owned container lifecycle`); "Session environment is fixed by the launcher" and "Shell mode passes its arguments" (`Transparent invocation and terminal handling`, `Extra variables forwarded by name`); "Session name and init process" (`Owned container lifecycle`); "Read-only engine queries are bounded" (`Verified launch engine`); "First-user setup guidance" (`First-user setup and migration guidance`); "Local or explicit same-host Unix execution" (`Supported launch contexts`); "Preserve Podman verification response boundaries" (`Single-record launch verification response`).
- **Removed shared-behavior copies now in the reference:** "Allocate directory-based names from all containers" (`Workspace-index container names`); "Bound interrupted container creation" (`Interrupted creation reconciliation`); "Interrupted creation is recovered by ownership label" (`Interrupted creation reconciliation`); "Document verification input boundaries" (`Launch verification boundaries are documented`).
- **Split:** "Case-insensitive YOLO environment values" keeps `HULL_JADE_YOLO` adding `--yolo` and native-argument behavior; boolean validation, shell/probe exclusion, documentation and the boundary are in `container-launcher/Approval bypass preference validation`, `container-isolation/Shell options do not weaken the network boundary` and `container-launcher/Leftover delegation opt-in is refused`. "Separate OpenAI authentication profiles" keeps the OpenAI profile hosts, credential and extension behavior; named profiles for other upstreams and browser-callback rules are in `network-egress/Other provider upstreams need named profiles`, and wildcard rejection is in `network-egress/Exact destination enforcement outside the agent`.
- **Agent rules kept:** "Codex native sandbox under the outer boundary" and "Protected Codex arguments by mode".
- **Entrypoint requirement added:** "Runtime image entrypoint and home" states the `codex` entrypoint, `/hull-home` and `CODEX_HOME=/hull-home/.codex` from `Containerfile` and the profile.

**Exception reasons edited.** `container-launcher` "Offline is the default runtime mode" names "Runtime modes with a profile default". `runtime-image` "The runtime image starts Bash" names `container-session` "Runtime image entrypoint and home".

**Checks.**
- `python3 -I tools/propagate.py ../hull-jade hull-ref-22 HEAD` from `hull-core`: `requirement work: 2`, both `range` (`session-container-engine` "Nested containers have no default task limit" and "Nested engine defaults and PID-namespace-safe reconciliation", both missing).
- `openspec validate --specs`: 23 passed, 0 failed.
- `git diff --check`, `python3 -I ../hull-core/tools/legacy-names.py .` and the title search outside archive and validation record: passed.
- `python3 -I .github/scripts/privacy.py check --ref refs/heads/align-wrapper-specs-fixes`: passed.
- Own-capability check: no restatement remains; each split states only the agent's part; an own requirement states the `codex` entrypoint of `Containerfile`.

No runner mode covers these specification and document changes.

### Warning fixes after verification (2026-12-24)

**Housekeeping.** Branch `align-wrapper-specs-warnings` from `main`. Product specs take the reference texts of group 13: `runtime-image` "The runtime image home and working directory" and "The runtime image provides the common toolset" added, "The runtime image sets the default editor" removed, `runtime-image` "A terminal editor is available in the runtime image" removed and declared `omitted`, and `container-launcher` "Session containers carry one ownership label" added with `io.hull-jade` names.

**Own-capability change.** `container-session` "Runtime image entrypoint and home" is renamed "Runtime image entrypoint" and narrowed: it states the `codex` entrypoint and `CODEX_HOME=/hull-home/.codex`; `runtime-image` "The runtime image home and working directory" states the home and working directory. No other own-capability decision changes.

**Exceptions.**
- Added `runtime-image` "A terminal editor is available in the runtime image" (`omitted`, digest `7e215bdaae5e7594dfbc9ae00933a8acca73048ea682644ccc024dd526233dca`): `Containerfile` does not install `nano`.
- Edited `runtime-image` "The runtime image starts Bash" (`omitted`, digest `f35bfa64762ef87e6b6ba51e443bcbd08c8c2741ce2171fbb33c13501cc1c855`): the reason names `container-session` "Runtime image entrypoint".

**Defects found.** `hull-jade`'s `Containerfile` does not install `nano`, so the product terminal-editor requirement does not hold for its image; the omitted exception declares it and the shared memory records the maintenance change that adds `nano`.

**Checks.**
- `python3 -I tools/propagate.py ../hull-jade hull-ref-22 HEAD` from `hull-core`: `requirement work: 2`, both `range` (`session-container-engine` "Nested containers have no default task limit" and "Nested engine defaults and PID-namespace-safe reconciliation", both missing); no stale, unknown or unneeded exception.
- `openspec validate --specs`: 23 passed, 0 failed.
- `git diff --check`, `python3 -I ../hull-core/tools/legacy-names.py .` and the title and sentence search outside archive and validation record: passed.
- Image check: every applicable `runtime-image` product requirement and the own entrypoint requirement match `Containerfile`; "A terminal editor is available in the runtime image" and "The runtime image starts Bash" are declared `omitted`.
- `python3 -I .github/scripts/privacy.py check --ref refs/heads/align-wrapper-specs-warnings`: passed.

No runner mode covers these specification and document changes.

## Real-account checks (2026-12-23)

The operator reported that they tested every version of `hull-jade` pushed
to GitHub with a real account, in provider mode, on the Mac and on Windows.
That covers `v1.2.0` and `main` as pushed on 2026-12-23, both with Codex
0.179.0. The report names no policy profile.

This resolves the real-account follow-up of
[Agent CLI update (2026-12-20)](#agent-cli-update-2026-12-20).
Authenticated checks that older records list as not yet covered stay as
they are.

## Stale engine wording (2026-12-23)

The [`hull-ref-21` adoption](#adoption-of-hull-ref-21-2026-12-22) of the reference found text that still tied the session engine to the images of the toolchain library. A search of the family's current documents and specs by this update found the rest. Since `always-start-session-engine`, every session starts the engine unless `HULL_JADE_ENGINE=0`. This maintenance update corrects:

- `AGENTS.md`: the session container engine sentence of "Build, Test, and Development Commands".
- `docs/setup.md`: the engine image paragraph said that sessions run the engine when the toolchain library holds image toolchains.
- `docs/setup.md`: the sentence on sessions before the one-time image store rebuild. They start their engine without the library's image store and warn, as the scenario "Store written for fuse-overlayfs" of `session-container-engine` states, instead of starting without an engine.

`CHANGELOG.md` gains a `Fixed` entry under `[Unreleased]` for the setup guide.

The adoption applied the `always-start-session-engine` deltas to `session-container-engine`, but scenarios of this wrapper's own specs still tied the engine, or the absence of `CONTAINER_HOST`, to library images. They now follow the adopted requirement "Engine in every session". The edits are made in place in the main specs, as rule D4 of `define-two-cycle-process` applies adoption deltas. Changed lines:

- `openspec/specs/network-egress/spec.md` line 37, scenario "Unrestricted keeps current behavior": a session container engine unless `HULL_JADE_ENGINE=0`, instead of "when the library holds an image".
- `openspec/specs/container-isolation/spec.md` lines 408 and 409: the scenario "Session without library images" becomes "Session without an engine", for a session started with `HULL_JADE_ENGINE=0`. Its outcome is unchanged.

No code or test changes. The behavior is the one `hull-ref-21` brought.

A subagent on a cheaper, faster model ran the unit command from a prepared script, with its own scratch directory and one log per wrapper. Its report was checked against the logs. The other checks ran in the working session. None used the container engine.

| Check | Result |
| --- | --- |
| Reference `tools/legacy-names.py` on the wrapper, and `git diff --check main HEAD` | Passed. |
| `render_docs.py --check --target ../hull-jade --tag hull-ref-22`, with the renderer of `hull-ref-22` | Passed. The renderer of `hull-core` `main` reports `docs/toolchains.md` as out of date, because `align-nested-task-limit` changed its template after the tag; the next adoption brings it. |
| `openspec validate --specs` | Passed: 16 items. With `--strict`, 11 items fail on 28 warnings, "Requirement text is very long (>500 characters)", the same as on `main`; the changed scenarios add or remove none. |
| `HULL_TEST_TMPDIR=<scratch directory> python3 -B -m unittest -v tests.test_reference_copy tests.test_alignment tests.test_agent_profile tests.test_release_packaging`: the host unit modules of the adoption checklist, and the changelog tests | Passed: 92 tests, none skipped. |
| `privacy.py staged` before each commit, and `privacy.py check --ref refs/heads/fix-stale-engine-wording` | Passed. |

No runner mode or other check covers these files, so none is unavailable.

### Follow-up after closure

- Check hosted CI after the operator pushes `main`.

## Adoption of `hull-ref-22`: 2026-12-23

**Adopted.** `hull-core` tag `hull-ref-22`, commit `439f7409ac242912037f36332bb44010534fdf12`, from `hull-ref-21`. `tools/propagate.py` copied three changed shared files, with none added or removed: `tests/guard_runtime_fixture.py`, `tests/test_session.py` and `tests/test_setup.py`. The `tests/test_reference_copy.py` manifest moved to the tag, and the tag and commit moved in `AGENTS.md`, `README.md`, `docs/setup.md` and `docs/network-contract.md`. The plan printed no `review:` or `migration:` line.

**Evidence.** The [reference validation](https://github.com/yarilc/hull-core/blob/a0bd1ece3745ae9e3ceeb2b08eb60c03f32c9821/docs/validation.md#tag-hull-ref-22-2026-12-22) holds the reference's checks of the shared files. Its one reference change, `host-runs-on-wsl-and-macos`, has no spec in this wrapper, and its changelog entry concerns only the reference's setup guide. The adoption checklist used map SHA-256 `d520288993127d23a4577539550c30a9d13c40e711ac65e60a59bc68d6653e56`.

**Session.** Linux `aarch64`, kernel `7.2.11-300.fc45.aarch64`, Python 3.11.2, with the workspace on `virtiofs` and `/tmp` `noexec`, and a rootless Podman 6.2.1 engine over TCP without registry access. A subagent on a cheaper, faster model ran a prepared script with private workspace `HULL_TEST_TMPDIR` and `TMPDIR` directories and one log per command. Its report was checked against the logs. None of these checks used the container engine.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 62 tests. |
| Beyond the checklist: `python3 -m unittest tests.test_setup_wrapper`, which imports the copied `tests/test_setup.py` | Passed: 12 tests. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| Reference renderer, `--check --target ../hull-jade --tag hull-ref-22` | Passed. |
| `git diff --check` | Passed, on the working tree before the commit. |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable: `localhost/hull-jade:latest` is absent, and the session engine cannot resolve the image registry to build it. |
| CI-equivalent packaging dry-run at adoption commit `1ced3798a9db1c38687d6c103ecfdc35b7e663b3` | Passed (`--source-repository yarilc/hull-jade`, `--source-revision 1ced3798a9db1c38687d6c103ecfdc35b7e663b3`, `SOURCE_DATE_EPOCH=1797984824`, `sha256sum -c SHA256SUMS` OK). `Verified hull-jade-v1.2.0.tar.gz and hull-jade-v1.2.0.zip (90 files): identical trees, manifest complete, --hull-version and --hull-help passed`. The temporary archives were removed. |
| `python3 -I .github/scripts/privacy.py staged` and `check --ref refs/heads/adopt-hull-ref-22` | Passed. |

Follow-up after closure:

- On WSL or the macOS Podman Machine, from `hull-core`, at the next product release: `bash tools/adoption-run.sh ../hull-jade hull-ref-15 <new reference>` (pending). It runs `--setup-runtime` and the other runner modes in full.
- Check hosted CI after the operator pushes the merge.

## Change: host-runs-on-wsl-and-macos (2026-12-22)

On SELinux engines, the runtime runner disables labels for the container
that mounts the engine socket. The containers it starts retain their labels.
It forwards `HULL_TEST_ENGINE_SAMPLE` when set. Setup acceptance compares the stable
fields and permissions of reports that require requalification. Reusable reports still
require identical bytes.

`tests/test_runtime.py` selects the admitted Alpine 3.25.1 children `sha256:4982316723c1242097cdb63f1362899011d8f95168da8a619a774453b7d9e1c1` (`amd64`) and `sha256:b5ac4df5e99669dffdfe70f57cf3002dc86c84de66424814811c8c035428ed4a` (`arm64`). [Alpine pin admission](https://github.com/yarilc/hull-core/blob/ac7cbfe45377ed8ba2e18351204abb052e6a5100/docs/validation.md#change-migrate-guard-compiler-alpine-2026-12-19)

The working session used Linux `aarch64`, Python 3.11 and a rootless session
Podman engine. The unit runs used separate private workspace directories.

| Check | Result |
| --- | --- |
| Adoption unit command (`test_reference_copy`, `test_alignment`, `test_agent_profile`, `test_image_pins`, `test_setup_wrapper`) | 83 passed on both this branch and `main`. |
| `bash -n tests/run-runtime.sh`, Python compile, legacy-name and diff checks | Passed. The old Alpine pin is absent from `tests/`. |
| Stubbed Podman and synthetic qualification reports | Passed. The six combinations verified SELinux on and off with populated, unset and empty sample overrides. The report checks accepted refreshed measurement fields and rejected changes to the identity, permissions and reusable bytes. |
| CI-equivalent packaging of `1f828635639e219e06dfb100a420c157cf23accc` | Passed with `--source-repository yarilc/hull-jade`, `--source-revision 1f828635639e219e06dfb100a420c157cf23accc` and `SOURCE_DATE_EPOCH=1797981469`. `sha256sum -c SHA256SUMS` passed. `Verified hull-jade-v1.2.0.tar.gz and hull-jade-v1.2.0.zip (90 files): identical trees, manifest complete, --hull-version and --hull-help passed`. |
| `privacy.py staged` and `privacy.py check --ref refs/heads/host-runs-on-wsl-and-macos` | Passed. |
| ShellCheck, `--setup-runtime` and the default runtime mode | Unavailable. The pinned ShellCheck and wrapper runtime images were absent. The session engine could not resolve the image registry. |

### Follow-up after closure

- Run this wrapper's adoption checklist on WSL or the macOS Podman Machine
  at the next product release. Include the runtime checks listed as unavailable.
- Check hosted CI after the operator pushes the merge.

## Adoption of `hull-ref-21`: 2026-12-22

**Adopted.** `hull-core` tag `hull-ref-21`, commit `ac7cbfe45377ed8ba2e18351204abb052e6a5100`, from `hull-ref-20`. `tools/propagate.py` copied 46 changed shared files, with none added or removed: `.github/scripts/package_release.py`, `.github/scripts/privacy.py`, `launcher/core.sh`, `launcher/engine/containers.conf`, `network/README.md`, `network/agent_profile.py`, `network/control.py`, `network/hull-fetch`, `network/mirror_policy.py`, `network/proxy.py`, `network/qualification_probe.py`, `network/qualification_proxy.py`, `network/qualification_records.py`, `network/qualify.py`, `network/relay.py`, `network/session.py`, `setup/acl.py`, `setup/common.py`, `setup/engine.py`, `setup/netlog.py`, `setup/setup.py`, `setup/toolchains.py`, `tests/fake_podman.py`, the eight fixture help files `tests/fixtures/{agent,shell-agent}/help/{acl,main,netlog,toolchain}.txt`, `tests/test_acl.py`, `tests/test_alignment.py`, `tests/test_engine.py`, `tests/test_guard.py`, `tests/test_launcher.py`, `tests/test_macos_launcher.py`, `tests/test_netlog.py`, `tests/test_network_policy.py`, `tests/test_qualification.py`, `tests/test_release_packaging.py`, `tests/test_session.py`, `tests/test_setup.py`, `tests/test_tls_proxy.py`, `tests/test_toolchains.py` and `tests/windows/shim_tests.ps1`. The `tests/test_reference_copy.py` manifest moved to the tag. `README.md`, `docs/{mirrors,security,toolchains,windows}.md` and `help/{acl,main,netlog,toolchain}.txt` were re-rendered from `hull-core`'s templates, and the tag references in `AGENTS.md`, `docs/setup.md` and `docs/network-contract.md` moved to `hull-ref-21`. The 13 commit-pinned record links of `docs/network-contract.md` were kept unchanged. The plan listed no `review:` or `migration:` line.

**Evidence.** The [reference validation](https://github.com/yarilc/hull-core/blob/ac7cbfe45377ed8ba2e18351204abb052e6a5100/docs/validation.md#release-hull-ref-21-2026-12-22) lists the 13 reference changes the tag carries and holds the reference's checks of the shared files, with its runner modes. The adoption checklist used map SHA-256 `8219f96c605262d19e594a56823e48a248eb02e950c80f8467145236d72efea9`.

**Wrapper edits:**

- The `[Unreleased]` section of `CHANGELOG.md` carries the reference's entries since `hull-ref-20`, worded for this wrapper: tunnel grants, `--hull-netlog --denied`, `HULL_JADE_ENGINE`, the engine's CPU budget and exec cleanup, the engine in every session, `HULL_JADE_TOOLCHAINS=0` keeping the engine (breaking) and the mirror sessions' CONNECT frontend, and the advanced setup fix for a profile without shared directories.
- `tests/test_wrapper.py`, `RuntimeTests` in `tests/test_runtime.py` and `tests/test_network_runtime.py` set `HULL_JADE_ENGINE=0` by default, as the reference's harnesses do (design D8 of `always-start-session-engine`). `SessionEngineTests` keeps the engine.
- In `SessionEngineTests`, `test_no_engine_without_library_images` became `test_engine_without_library_images`, as in the reference: without library images a session now has an engine on `tcp://127.0.0.1:2375` with an empty image store.
- Mirror sessions now run the CONNECT frontend (`add-acl-tunnel-grants`): in `tests/test_wrapper.py`, `test_mirror_protected_arguments_without_provider_overrides` expects the relay switch `--mirror-with-provider`. The host run of the unchanged test failed on the old switch.

**Specs.** By rule D4 of `define-two-cycle-process`, the reference deltas were applied directly to this wrapper's main specs, with no wrapper OpenSpec change. Each requirement is a three-way merge of this wrapper's text, the reference's `hull-ref-20` text and its `hull-ref-21` text, with this wrapper's names:

- `network-egress`, from `add-acl-tunnel-grants`: "Restricted sessions have no direct external path" merged word by word without conflict; "Client compatibility does not establish enforcement" merged by hand: the reference's edit applied to this wrapper's wording; "Credential-free local enforcement qualification" merged word by word without conflict.
- `session-container-engine`, from `always-start-session-engine` and `tune-session-engine-capacity`: "Engine for sessions with library images" was renamed "Engine in every session". "Engine in every session" replaced, because this wrapper held the old reference text; "Engine mounts only the workspace and the image store" replaced, because this wrapper held the old reference text; "Engine documentation" replaced, because this wrapper held the old reference text. "Engine storage on kernel overlay" and "Engine budgets" were replaced, because this wrapper held the old reference text. "Empty image store at launch", "Engine errors name the opt-out", "Engine setting in wrapper help" and "Prompt cleanup of finished exec sessions" were added.
- `toolchain-library`, from `always-start-session-engine`: "Self-describing library for the agent" replaced, because this wrapper held the old reference text; "Image removal waits for idle engines" replaced, because this wrapper held the old reference text.
- `container-setup`, from `fix-hull-ref-20-adoption-defects`: "State mode explanation names the shared directories" was added.

The other reference changes carry no delta for a capability of this wrapper.

**Session.** Linux `aarch64`, kernel `7.2.11-300.fc45.aarch64`, Python 3.11.2, with the workspace on `virtiofs` and `/tmp` `noexec`. The session reached a shared rootless Podman 6.2.1 engine over TCP (client 4.3.1, `crun`, `cgroupfs`), and could not start a session container engine there (`newuidmap`), as the reference's record states.

- Claude Haiku subagents ran a prepared script with its own log: the checklist's unit command with a private workspace `HULL_TEST_TMPDIR`, then `tests/test_wrapper.py` with a native `TMPDIR`. A first run used a longer fixture path. Each report was checked against its log, and none of these checks used the container engine.
- `--hull-build` refuses a TCP engine, so `localhost/hull-jade:latest` was built with `podman build --format docker`, the `build-ca` secret and the launcher's `build-inputs-hash` label `aae4f99a215863de9a06c07afba4ed278f7e93b47482acaba0d9a88bec5600ec`: image `d914174c1090b1fa8a2090c8e4a069af6750a3a43e98a2725a0cbe82dc56d3eb`, `arm64`. `localhost/hull-jade-engine:latest` (`podman build --pull=never launcher/engine`) is image `7721eb39db932ce7a4326272579d8abdae8225607414264e20beb960d53cf177`, and `localhost/hull-jade-guard-toolchain:development` is image `0af81efbad8d0c3dd46ca63c960248424aa313e32712e5d94db861ae7fbaa05d`, both the reference's images.
- The runner modes ran serially in the main session, on the working tree that became the adoption commit. A scratch copy of `tests/run-runtime.sh` ran from the checkout's absolute path and as the engine user (`--user 1000:1000`), because the session UID 501 cannot write the engine-owned test volume. No other line changed.
- A sampler counted the running containers every second. No run had more than two.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile tests.test_image_pins tests.test_setup_wrapper` | Passed: 83 tests, none skipped. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| Beyond the checklist: `python3 -m unittest tests.test_wrapper` on the host | 14 tests, 1 failure: `test_qualification_probe_receives_no_codex_arguments`, because its isolated qualification home lies under the workspace fixture, and the launcher refuses a guest cache on `virtiofs`. It passed in `--wrapper` mode on native storage. |
| `bash tests/run-runtime.sh --setup-runtime`, `test_unrestricted_fresh_setup_and_shell` | Failed for the session's reason: setup's smoke session now starts the container engine (`always-start-session-engine`), and the engine did not start in this session: it did not answer as a rootless engine, or it was gone before its budget inspection (`no such container`). The reference's `--setup-runtime` failed the same way. |
| `bash tests/run-runtime.sh --qualification`, 56 of 62 cases | Passed, none skipped: the 54 `QualificationContracts` cases, `test_ordinary_report_check_interruption_preserves_shutdown_budget` and `test_record_publication_is_atomic_and_refuses_unsafe_paths`. |
| `bash tests/run-runtime.sh --wrapper` | Passed: 14 tests, none skipped. |
| `bash tests/run-runtime.sh`, 13 of 17 `RuntimeTests` cases | 12 passed and none skipped. `test_tools_and_codex_sandbox_without_capabilities` failed for the session's reason, as at `hull-ref-20`: `bwrap: Can't mount proc on /proc: Operation not permitted`, because this session refuses a new `proc` mount. Not run, because each needs a third container at once: `test_concurrent_reservation_with_stopped_container`, `test_containerized_caller_with_remapped_socket`, `test_process_rlimit_counts_per_container` and `test_toolchain_library_sources_environment_and_read_only_mount`. |
| `bash tests/run-runtime.sh --network` | `NetworkRuntimeInstallation`: `test_checkout_installation_holds_every_qualified_file` passed. |
| Unavailable in the session | `bash tests/run-runtime.sh -k SessionEngineTests` (4 cases), the other `--setup-runtime` cases (`test_fresh_provider_new_terminal_rerun_offline_and_failed_update`), the other six `QualificationRuntime` cases of `--qualification` and the 9 `NetworkRuntime` cases of `--network`. They need at least three containers at once, and the session runs at most two; the session engine also cannot start here. |
| Reference renderer, `--check --target ../hull-jade --tag hull-ref-21` | Passed. |
| `git diff --check` | Passed, on the working tree before the commit. |
| `openspec validate --specs --strict` (OpenSpec 2.4.1) | No errors. 28 warnings in 11 of 16 specs, the same requirements and messages as on `main`: all for requirement text that already exceeded 500 characters. |
| CI-equivalent packaging dry-run at adoption commit `ed27f344fb2a5fcfe3a76fb43b16924725de2270` | Passed (`--source-repository yarilc/hull-jade`, `--source-revision ed27f344fb2a5fcfe3a76fb43b16924725de2270`, `SOURCE_DATE_EPOCH=1797973545`, `sha256sum -c SHA256SUMS` OK). `Verified hull-jade-v1.2.0.tar.gz and hull-jade-v1.2.0.zip (90 files): identical trees, manifest complete, --hull-version and --hull-help passed`. The temporary archives were removed. |
| `python3 -I .github/scripts/privacy.py check --ref refs/heads/adopt-hull-ref-21` | Passed. |

Follow-up after closure:

- On WSL or the native Linux host, from `hull-core`, at the next product release: `bash tools/adoption-run.sh ../hull-jade hull-ref-20 hull-ref-21` (pending). It runs the runner modes in full, including those unavailable here.
- On a Windows host, from `hull-core`: `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>`, on Windows PowerShell 5.1 (pending).
- On each host where this wrapper is installed (pending): rerun `--hull-setup`, because the engine image and the shared setup change, then open a session and confirm that its container engine starts.

## Node.js 24 runtime base (2026-12-20)

This wrapper's part of the `hull-core` planned change
`migrate-hull-runtime-node24`, shipped in product release `v1.2.0`. The
admission, the Node.js 22 to 24 notes and the CLI engine constraints are in
`hull-core` `docs/validation.md`, "Change `migrate-hull-runtime-node24`".
The `hull-core` recheck at 2026-12-20T23:19Z admitted the Node.js 24 index
below: Docker Hub still served it, with no push after 2026-12-19T08:40:29Z,
and nodejs.org listed no Node.js 24.x newer than v24.24.0. The wrapper keeps
`hull-ref-20`.

- **Change:** the root `Containerfile` `FROM` line moves from
  `node:22-bookworm-slim@sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070`
  to
  `node:24-bookworm-slim@sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202`,
  the digest `hull-core` pins. Also edited: `Containerfile`, the "Image" and "Updating pinned image inputs" sections of `docs/codex.md`, `agent/policies/default.json` `tested.node`, which reads `24.24.0 (version query only)` (previously `22.23.4`), and the requirement "Runtime image inputs are pinned" of `openspec/specs/runtime-image/spec.md`, whose text names `node:24-bookworm-slim`. `CHANGELOG.md`
  names the previous and new lines. No other pin changes.
- **Image:** `podman build --pull=never` on the session's aarch64 engine
  passed, with the Debian packages fetched over verified HTTPS. In the
  image (`66ff97290e42`): Node.js v24.24.0, npm 11.21.3, Debian 12.15,
  `libc6` 2.36-9+deb12u15, no `openspec`; `codex --version` printed `codex-cli 0.179.0` once `CODEX_HOME` existed; without it, Codex warns first that `/hull-home/.codex` does not exist, as sessions never see.
- **Unit tests on the session host** (`HULL_TEST_TMPDIR` on the workspace
  mount): `test_image_pins`, `test_agent_profile`, `test_network_policy`,
  `test_alignment` and `test_reference_copy` ran 89 tests, OK.
  `legacy-names.py` of `hull-core` and `git diff --check` passed.
- **`test_wrapper`** in `localhost/docgen:1.0.0`, because the session host
  denies Unix sockets: 14 tests, OK.
- **Unavailable in the session:** the runner modes of the adoption checklist
  (`--setup-runtime`, `--qualification`, `--wrapper`,
  `-k SessionEngineTests` and `--network`), the session engine and guard
  toolchain images they use, and a maintenance rebuild through the wrapper,
  because the session's Podman service is reached over TCP and the launcher
  accepts only a same-host Unix launch service; the amd64 image. They move to
  the host runs of product release `v1.2.0`.

## Reference changelog entries for v1.2.0 (2026-12-20)

A maintenance update before step 3 of the product release (`hull-core`
`docs/release-cycles.md`). This wrapper shipped `hull-ref-15` in `v1.1.0` and
adopted `hull-ref-16` to `hull-ref-20` without changelog entries. The
`## [Unreleased]` section now carries the reference's unreleased entries, as
completed in `hull-core` ("Changelog completion for v1.2.0"), with the
reference's variable prefix replaced by this wrapper's. An adoption line names
the reference range, and this wrapper's own entries stay in place.
`git diff --check` passed.

## Tests read the agent CLI pin (2026-12-20)

The version assertions read the `Containerfile` pin `0.179.0`. The 89 host unit tests
passed on `main`, the change branch, and a disposable copy with pin
`0.179.1`. The runtime expectations matched the version evidence and the
changed Python modules passed `py_compile`. Both release archives passed
the packaging dry-run, checksum and extracted-tree checks. The legacy
name scan and branch diff check passed.

Pending after the next product release: `--network` and `--setup-runtime` via
`tools/adoption-run.sh` on WSL or the native Linux host. The session
had a TCP Podman service and lacked the wrapper runtime image. See the
[family validation record](https://github.com/yarilc/hull-core/blob/b598dc2b46b721ca6600df147e8d2928caafa777/docs/validation.md#change-define-two-cycle-process-2026-12-20).

## Agent CLI update (2026-12-20)

One update check at 2026-12-20T01:29Z covered the six agent CLIs of the family,
under the admission policy in `hull-core` `docs/propagation.md` ("Updating pinned
upstream inputs"). This record holds this wrapper's input. OpenCode
(`hull-slate`) and Antigravity (`hull-cobalt`) were held: each has a younger
release under 36 hours whose fixes may touch the candidate.

| Input | Current pin | Releases after the pin (publication time, source) | Excluded (condition, source read) | Decision | Pending (candidate at) |
| --- | --- | --- | --- | --- | --- |
| Codex (`@openai/codex`) | `0.173.0` | `0.174.0` to `0.178.0` (12-04 to 12-15); `0.179.0` (12-17T23:07Z npm, 12-17T22:51Z GitHub release; the later time counts) | `0.180.0-alpha.*`: pre-releases. The release notes from `0.174.0` to `0.179.0` were read: no hotfix or regression is announced for `0.179.0` | admit `0.179.0` | none |

- **Static inventory:** the `linux-arm64` packages keep the same OpenAI hosts.
  `0.179.0` adds the Statsig endpoints `featureassets.org`,
  `prodregistryv2.org` and `statsigapi.net`. No profile allows them, so
  provider sessions deny them, and the protected `-c analytics.enabled=false`
  stays.
- **Protected overrides:** `0.175.0` restricted `-c` and `--config` to legacy
  configuration keys. The `0.179.0` binary accepts all eleven protected
  overrides of `agent/launcher.sh`, and `codex features list` shows their
  values. It refuses an unknown key with an error, so a launch fails visibly if
  an override stops being accepted.
- **Native sandbox:** `codex sandbox --enable use_legacy_landlock` still stops
  with "requires bubblewrap" before the command runs, as
  `test_codex_native_sandbox_fails_closed_under_the_guard` expects.
- **Behavior notes from the release notes:** `codex cloud` and `codex apply`
  were removed (`0.175.0`). The approval default moved to automatic review in
  `0.175.0` and back to manual in `0.176.0`. External agent memory import is on
  by default (`0.179.0`).

- **Session checks** (Linux `aarch64`, Python 3.11.2, session engine Podman
  6.2.0): The modules `test_image_pins`, `test_agent_profile`,
  `test_network_policy`, `test_alignment`, `test_reference_copy`,
  `test_release_packaging`, `test_wrapper` and `test_setup_wrapper` ran 143
  tests on the branch and on `main`. 142 passed on both.
  `test_qualification_probe_receives_no_codex_arguments` failed on both, because
  the session's temporary directory is on virtiofs and the guest cache must be
  on native guest storage. The runtime test modules compile. `git diff --check`,
  the legacy-name check and the branch privacy check passed.
- **Image build:** `podman build --pull=never` from the pinned base built image
  `bbfcdd5221af`. In a container with no network, a read-only root, all
  capabilities dropped and user 1000, the CLI reported `codex-cli 0.179.0`.
- **Packaging:** the release packaging dry-run and `--verify-archives` passed
  at the record commit.
- **Unavailable in the session:** the runner modes, which need a protected
  installation, the guard and more than two containers.

Follow-up after closure:

- On each host, rebuild with `HULL_JADE_MAINTENANCE=1 --hull-build` and rerun
  `--hull-setup`, because the runtime image identity changes.
- A provider session with a real account, separately authorized by the
  operator: passed, see "Real-account checks (2026-12-23)" above.

## Adoption of `hull-ref-20`: 2026-12-19

**Adopted.** `hull-core` tag `hull-ref-20`, commit `1c2859840711160633d319274258df359e025ba0`, from `hull-ref-19`. `tools/propagate.py` copied 15 shared files: `.github/scripts/package_release.py`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `launcher/engine/Containerfile`, `network/Containerfile`, `network/README.md`, `network/control.py`, `network/guard-build.Containerfile`, `tests/test_alignment.py`, `tests/test_guard.py`, `tests/test_launcher.py`, `tests/test_platform.py`, `tests/test_release_packaging.py`, `tests/test_setup.py` and `.github/scripts/privacy.py`. The privacy gate `.github/scripts/privacy.py` is new in this wrapper. The `tests/test_reference_copy.py` manifest moved to the tag, `README.md` was re-rendered from `hull-core`'s templates, and the tag references in `AGENTS.md`, `docs/setup.md` and `docs/network-contract.md` moved to `hull-ref-20`. The 39 commit-pinned record links of `docs/network-contract.md` were kept unchanged.

**Evidence.** The [reference validation](https://github.com/yarilc/hull-core/blob/1c2859840711160633d319274258df359e025ba0/docs/validation.md#release-hull-ref-20-2026-12-19) lists the changes the tag carries and holds the reference's checks of the shared files, with its runner modes. The adoption checklist used map SHA-256 `8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608`.

**Wrapper edits.** None. The two `AGENTS.md` lines that name `.github/scripts/privacy.py` belong to the family block, and they are correct now that the file exists. `migration_notes()` returns `[]`.

**Specs.** The archived change `2026-12-19-adopt-hull-ref-20` synced `network-egress` with `fix-non-dumpable-guard-tests`. In "Restricted sessions run the application under a confined init", the waiting guard is non-dumpable, and the "Confined supervisor" scenario adds that the application cannot list the waiting guard's descriptors or open its memory. The block starts from this wrapper's text, which already carried the reference's wording, and keeps every scenario.

**Session.** Linux `aarch64`, Python 3.11.2, private `0700` workspace-mounted `HULL_TEST_TMPDIR` (`/tmp` is `noexec`). One Claude Haiku subagent ran a prepared script with its own log: the unit triad, `legacy-names.py`, `git diff --check`, the tagged render check, `openspec validate --specs --strict` against `main`'s warnings, the packaging dry-run at the adoption commit and the privacy check of the branch. Its report was checked against its log, and none of these checks used the container engine.

The runner modes ran serially in the main session, on the session's TCP-connected Podman 6.2.0 engine, by the method of the reference's "Release `hull-ref-20`" record:

- `--hull-build` refuses a TCP engine, so `localhost/hull-jade:latest` was built with `podman build --format docker` and the launcher's `build-inputs-hash` label `11043942b777de4f4552456406d80c81d890a4c57f3616870bda395b947cf6aa`: image `94ae1e00fd51ddf5323d56c51fc19ea898e690f64d6fe6b1482727af9fe88a43`, `arm64`. The guard toolchain `localhost/hull-jade-guard-toolchain:development` was built from `network/guard-build.Containerfile` on Alpine 3.25.1: image `4dcdcb7b36995d7e7bf69f8de738ec627599fac002081496fe102d461f7c0964`.
- A scratch copy of `tests/run-runtime.sh` ran from the checkout's absolute path and as the engine user (`--user 1000:1000`), because the session UID 501 cannot write the engine-owned test volume. No other line changed.
- A sampler counted the running containers every second. No run had more than two: the runner and one test container.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 63 tests, none skipped. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| `bash tests/run-runtime.sh --setup-runtime`, the unrestricted cases | `test_unrestricted_fresh_setup_and_shell` passed. |
| `bash tests/run-runtime.sh --qualification`, 50 of 56 cases | Passed, none skipped: the 48 `QualificationContracts` cases, and `test_ordinary_report_check_interruption_preserves_shutdown_budget` and `test_record_publication_is_atomic_and_refuses_unsafe_paths`, the two `QualificationRuntime` cases the reference ran. |
| `bash tests/run-runtime.sh --wrapper` | Passed: 14 tests, none skipped. |
| `bash tests/run-runtime.sh --network`, `NetworkRuntimeInstallation` | `test_checkout_installation_holds_every_qualified_file` passed. |
| Unavailable in the session | `bash tests/run-runtime.sh -k SessionEngineTests` (4 cases), the other `--setup-runtime` cases (`test_fresh_provider_new_terminal_rerun_offline_and_failed_update`), the other six `QualificationRuntime` cases of `--qualification` and the 9 `NetworkRuntime` cases of `--network`. They need at least three containers at once, and the session runs at most two: the runner beside a session and its engine, the restricted setup's qualification, the qualification peer and probe, and the guarded proxy and agent. The session engine also never reached readiness in this session (`newuidmap`), as the reference's record states. |
| Beyond the checklist: `bash tests/run-runtime.sh`, 13 of 17 `RuntimeTests` cases | 12 passed and none skipped. `test_tools_and_codex_sandbox_without_capabilities` failed for the session's reason: Codex's own sandbox printed `CODEX_SANDBOX_RAN` and `CODEX_SANDBOX_WRITE_DENIED`, and bare `bwrap` stopped with `bwrap: Can't mount proc on /newroot/proc: Operation not permitted` inside the nested session engine, the session failure that earlier records of this wrapper name. Not run, because each needs a third container at once: `test_concurrent_reservation_with_stopped_container`, `test_containerized_caller_with_remapped_socket`, `test_process_rlimit_counts_per_container` and `test_toolchain_library_sources_environment_and_read_only_mount`. |
| Reference renderer, `--check --target ../hull-jade --tag hull-ref-20` | Passed. |
| `git diff --check` | Passed, between `main` and the adoption commit, and on the working tree. |
| Strict validation of `adopt-hull-ref-20` | Valid, with no warnings. The archive's proposal check warned that the Why section exceeded 1000 characters, and it was shortened to 745 characters before the commit. |
| `openspec validate --specs --strict` after the archive | No errors. 28 warnings in 11 of 16 specs, the same requirements and messages as on `main`: all for requirement text that already exceeded 500 characters. |
| CI-equivalent packaging dry-run at adoption commit `1c4f593d51ad43a10d924a83a6371c0f8b0310e9` | Passed (`--source-repository yarilc/hull-jade`, `--source-revision 1c4f593d51ad43a10d924a83a6371c0f8b0310e9`, `SOURCE_DATE_EPOCH=1797715839`, `sha256sum -c SHA256SUMS` OK). `Verified hull-jade-v1.1.0.tar.gz and hull-jade-v1.1.0.zip (90 files): identical trees, manifest complete, --hull-version and --hull-help passed`. The temporary archives were removed. |
| `python3 -I .github/scripts/privacy.py check --ref refs/heads/adopt-hull-ref-20` | Passed. |

Follow-up after closure:

- Pushed on 2026-12-19 at `6c424ea`. [Hosted CI failed at Host unit tests](https://github.com/yarilc/hull-jade/actions/runs/50550949832). The fix-wrapper-image-pin-tests change corrects the guard recipe's unpinned package test.
- On WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-jade hull-ref-19 hull-ref-20` (pending). It runs the runner modes in full, including those unavailable here.
- On each host where this wrapper is installed (pending): rerun `--hull-setup`, because the proxy, engine and guard images change, then confirm restricted qualification.

## Adoption of `hull-ref-19`: 2026-12-17

**Adopted.** `hull-core` tag `hull-ref-19`, commit `7d06d4ec04ba8ab26c66ad04331ae48375f28502`, from `hull-ref-18`. `tools/propagate.py` copied 10 shared files: `launcher/engine/Containerfile`, `launcher/engine/storage.conf`, `network/qualify.py`, `setup/engine.py`, `setup/setup.py`, `setup/toolchains.py`, `tests/test_engine.py`, `tests/test_qualification.py`, `tests/test_setup.py` and `tests/test_toolchains.py`. The `tests/test_reference_copy.py` manifest moved to the tag, `README.md` and `docs/toolchains.md` were re-rendered from `hull-core`'s templates, and the tag references in `AGENTS.md`, `docs/setup.md` and `docs/network-contract.md` moved to `hull-ref-19`. The 13 commit-pinned record links of `docs/network-contract.md` were kept unchanged.

**Evidence.** The [reference validation](https://github.com/yarilc/hull-core/blob/7d06d4ec04ba8ab26c66ad04331ae48375f28502/docs/validation.md#release-hull-ref-19-2026-12-17) holds the shared fixture unit results, Python 3.9 compilation and the packaging dry-run, and cites the macOS runtime evidence for the kernel-overlay engine. The adoption checklist used map SHA-256 `0b396a568f311178a932e50a7136dc31ba3e71730b98e8c822292a438e3e7bb4`.

**Wrapper edits:**

- `docs/setup.md` carries the reference's one-time image store rebuild, after its shared-store paragraph and before "The previous release is retained.": setup checks `.images/storage/overlay/.has-mount-program`, deletes an old-format store without image toolchains after consent, and otherwise stops with the steps for macOS and Windows (recreate the machine, restore, and rebuild the local images with their kits) and for native Linux (remove, rerun setup, add again).

The plan's `migration:` lines are gone (`migration_notes()` returns `[]`).

**Specs.** The archived change `2026-12-17-adopt-hull-ref-19` synced `session-container-engine`, `toolchain-library` and `container-setup` with `use-native-overlay-in-session-engine` and `rebuild-local-images-after-machine-recreation`. It added `Engine storage on kernel overlay`, `Old-format image store is refused`, `Restore reports local images lost with the machine`, `Setup deletes an empty old-format image store` and `Setup stops on an old-format store with image toolchains`; it added `Local images on machine hosts are documented` in the reference's final text: this wrapper never synced it from `document-machine-lease-contract`. The modified requirements start from this wrapper's own text and carry only the reference's edits.

**Session.** Linux `aarch64`, Python 3.11.2, private `0700` workspace-mounted `HULL_TEST_TMPDIR` (on `fuseblk`; `/tmp` is `noexec`). One Claude Haiku sub-agent per wrapper ran the unit triad, `legacy-names.py`, `git diff --check`, the tagged render check and strict OpenSpec validation on the uncommitted adoption, each report checked against its log; none of them used the container engine. The serial runner probes and the packaging dry-run ran in the main session, on the session's TCP-connected Podman 6.2.0 engine.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 63 tests, none skipped. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| `bash tests/run-runtime.sh` modes `--setup-runtime`, `--qualification`, `--wrapper`, `-k SessionEngineTests`, `--network` | Unavailable (exit `125`) because `localhost/hull-jade:latest` is absent and the localhost registry refused the connection. |
| Reference renderer, `--check --target ../hull-jade --tag hull-ref-19` | Passed. |
| `git diff --check` | Passed, against `main`, on the uncommitted adoption (untracked files included) and again on the adoption commit. |
| Strict validation of `adopt-hull-ref-19` | Valid, with no warnings. |
| `openspec validate --specs --strict` after the archive | No errors. 28 warnings in 11 of 16 specs, the same requirements and messages as on `main`: all for requirement text that already exceeded 500 characters. No added or modified requirement crosses the limit. |
| CI-equivalent packaging dry-run at adoption commit `1c311f54b16ca207685a848edda3e2bf3bd2dec0` | Passed (`--source-repository yarilc/hull-jade`, `--source-revision 1c311f54b16ca207685a848edda3e2bf3bd2dec0`, `sha256sum -c SHA256SUMS` OK). `Verified hull-jade-v1.1.0.tar.gz and hull-jade-v1.1.0.zip (90 files): identical trees, manifest complete, --hull-version and --hull-help passed`. The temporary archives were removed. |

Follow-up after closure:

- On WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-jade hull-ref-18 hull-ref-19` (pending). It covers the runner modes that need the wrapper's image.
- On each host where this wrapper is installed (pending): rerun `--hull-setup`, rebuild an old-format image store once as `docs/setup.md` describes, then open a Codex session with a library image and confirm that its engine runs on kernel overlay.

## Adoption of `hull-ref-18`: 2026-12-15

**Adopted.** `hull-core` tag `hull-ref-18`, commit `93259e4095c57536d51be6c6b385d43907f9dd48`, from `hull-ref-17`. `tools/propagate.py` copied 34 shared files and added `setup/cache.py`, `tests/test_cache.py`, `tests/fixtures/agent/help/cache.txt` and `tests/fixtures/shell-agent/help/cache.txt`. The `tests/test_reference_copy.py` manifest moved to the tag, and `README.md`, `docs/{linux,macos,windows,mirrors,security,toolchains}.md` and `help/{main,cache}.txt` were re-rendered from `hull-core`'s templates.

**Evidence.** The [reference validation](https://github.com/yarilc/hull-core/blob/93259e4095c57536d51be6c6b385d43907f9dd48/docs/validation.md#release-hull-ref-18-2026-12-15) holds the shared fixture unit results, Python 3.9 compilation, PowerShell checks and the packaging dry-run. The adoption checklist used map SHA-256 `df93ba54c90bc8562e50f4a050d9ea60c9992c1de0c859f469f8743b954051a3`.

**Wrapper edits:**

- `agent/launcher.sh` declares `AGENT_CACHE_DIRS=()` and `AGENT_SCRATCH_DIRS=()`: the profile declares no `native.cache_dirs` or `native.scratch_dirs`, and still no `native.exec_tmp`.
- `docs/setup.md` carries the reference's SELinux labeling paragraph; `AGENTS.md` lists `test_acl.py`, `test_netlog.py` and `test_cache.py` among the shared tests and describes the new temporary storage.
- `tests/test_runtime.py` checks the 128, 64 and 32 MiB `tmpfs` sizes, exhausts the 128 MiB `/tmp`, and checks a `noexec`, private `0700` guest-scratch `/hull-home` that is not a `tmpfs`.
- `tests/test_wrapper.py` points `XDG_CACHE_HOME` and `XDG_STATE_HOME` at a native temporary directory when its base lies on a host share, and its qualification probe case clears both, as the reference's tests do. Without it, every launch in the test refused the `virtiofs` guest cache under the session's workspace-mounted `HULL_TEST_TMPDIR`.

The plan's `migration:` lines are gone (`migration_notes()` returns `[]`), and `bash -n agent/launcher.sh` passes.

**Specs.** The archived change `2026-12-15-adopt-hull-ref-18` synced `container-isolation`, `container-setup`, `dependency-mirror`, `macos-launcher`, `network-egress`, `shared-launcher` and `windows-launcher` with the reference's storage changes, and added the `storage-classes` and `guest-cache-management` specs.

**Session.** Linux `aarch64`, Python 3.11.2, private `0700` workspace-mounted `HULL_TEST_TMPDIR` (on `virtiofs`; `/tmp` is `noexec`). Parallel Claude Haiku sub-agents ran the unit modules, each report checked against its log. `tests.test_wrapper` also ran in `localhost/docgen:1.0.0` (Python 3.12.3, as root, `--network=none`, `HULL_TEST_TMPDIR` on the container's native root filesystem). The three wrappers' candidate and `hull-ref-17` baseline runs shared the session's TCP-connected Podman 6.2.0 engine at the same time; no failure came from that sharing. The baseline is the wrapper's `main` at `hull-ref-17`, extracted with `git archive`. Static checks, the tagged render check, the serial runner probes and the packaging dry-run ran in the main session.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 63 tests, 1 skipped (`test_protected_path_and_writable_overlap`, needs `HULL_TEST_STATE_ROOT`). The sibling checks passed. |
| `python3 -m unittest tests.test_wrapper`, session host | 14 tests; 6 failing methods: the restricted cases, whose synthetic installation's `network/control.py` cannot bind its `AF_UNIX` socket here, and the qualification probe, whose fixture home lies on the `virtiofs` `HULL_TEST_TMPDIR`. On the `hull-ref-17` baseline 7 methods fail, a superset, with `ineligible restricted platform`, because its `tests/fake_podman.py` reports `amd64` on this `aarch64` session. No method fails only on the candidate. |
| `python3 -m unittest tests.test_wrapper`, Docgen | Passed: 14 tests. The baseline has 7 failing methods there, for the same `amd64` fixture reason. |
| `python3 -m unittest tests.test_setup_wrapper` | Passed: 12 tests. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| `bash tests/run-runtime.sh` modes `--setup-runtime`, `--qualification`, `--wrapper`, `default`, `--network` | Unavailable (exit `125`) because `localhost/hull-jade:latest` is absent and the localhost registry refused the connection. |
| Reference renderer, `--check --target ../hull-jade --tag hull-ref-18` | Passed. |
| `git diff --check`, `bash -n` on the entry, the core and the agent part | Passed. |
| Strict validation of `adopt-hull-ref-18` | No errors. 3 warnings, all for requirements whose text already exceeded 500 characters on `main`; no added or modified requirement crosses the limit. |
| `openspec validate --specs --strict` after the archive | No errors. 28 warnings in 11 of 16 specs, all for requirement text that already exceeded 500 characters on `main`, where 11 of 14 specs had 29. `container-isolation` "Launch inputs on SELinux hosts" now falls under the limit, and the new `storage-classes` and `guest-cache-management` specs pass. |
| CI-equivalent packaging dry-run at adoption commit `7fdaca056e0d5cfb5a90a9f078d6ff9684e5fd51` | Passed (`--source-repository yarilc/hull-jade`, `--source-revision 7fdaca056e0d5cfb5a90a9f078d6ff9684e5fd51`, `sha256sum -c SHA256SUMS` OK). `Verified hull-jade-v1.1.0.tar.gz and hull-jade-v1.1.0.zip (90 files): identical trees, manifest complete, --hull-version and --hull-help passed`. The temporary archives were removed. |

**Tag correction.** `hull-ref-18` moved before push from `6f3611f` to `93259e4`, whose shared `tests/test_alignment.py` replaces each whole guest directory declaration in `LauncherConsistency.test_agent_part_mismatch_is_detected`; the old case failed in wrappers that declare `native.cache_dirs` (see the reference record). This wrapper took the corrected file, and its manifest and the citations above moved to the new commit. The unit triad then passed again (63 tests, 1 skipped), and `legacy-names.py` and `git diff --check` passed. Haiku sub-agents ran the triad of the four adopted wrappers at the same time, each checked against its log.

Follow-up after closure:

- On WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-jade hull-ref-17 hull-ref-18` (pending). It covers the runner modes that need the wrapper's image.
- On a real host (pending): open a shared-state and an isolated-state Codex session, and confirm `/hull-cache`, `/hull-scratch`, the guest-scratch `/hull-home` and `--hull-cache list`.

## Adoption of `hull-ref-17`: 2026-12-14

**Adopted.** `hull-core` tag `hull-ref-17`, commit `6d60f4a00e3019c4aaf42402f7404573306268f3`, from `hull-ref-16`. The copied files are `setup/setup.py` and `tests/test_setup.py`. The `tests/test_reference_copy.py` manifest moved to the tag, and `README.md`, `docs/mirrors.md`, and `docs/toolchains.md` were re-rendered from `hull-core`'s templates.

**Evidence.** The [reference validation](https://github.com/yarilc/hull-core/blob/6d60f4a00e3019c4aaf42402f7404573306268f3/docs/validation.md#release-hull-ref-17-2026-12-14) holds the shared fixture unit results, Python 3.9 compilation, and real-Podman 6.2.0 verification. The adoption checklist used map SHA-256 `0ef556f5255e45fa60e794d8efad6eff0e90dae73c8b413eccfaff527ed5096e`.

**Guide edits** in `docs/setup.md`:

- Replaced the `"Wrappers share images."` section through the untag warning with the reference's `"Each wrapper owns its setup image IDs."` section (`isolate-wrapper-setup-images`).
- Added the consolidated shared-store upgrade reset checklist under `## Managed installation and launch` with `hull-jade` commands (`document-upgrade-shared-store-reset`).

The plan's `migration:` line for `docs/setup.md` is gone (`migration_notes()` returns `[]`).

**Specs.** The archived change `2026-12-14-adopt-hull-ref-17` synced `openspec/specs/container-setup/spec.md` with the updated `Manual tag removal keeps in-use images` requirement and the added `Per-wrapper setup image identity` and `Upgrade documentation covers shared-store reset` requirements.

**Session.** Linux `aarch64`, Python 3.11.2, private `0700` workspace-mounted `HULL_TEST_TMPDIR`. Parallel Gemini Hydrogen (`flash`) sub-agents ran the unit triad; static checks, tagged render check, serial runner probes, and the CI-equivalent packaging dry-run ran in the main session.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 61 tests, 1 skipped (`test_protected_path_and_writable_overlap`, needs `HULL_TEST_STATE_ROOT`). The sibling check at `hull-ref-17` passed. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable (exit `125`) because `localhost/hull-jade:latest` is absent and the localhost registry refused the connection. |
| `bash tests/run-runtime.sh --wrapper` | Unavailable (exit `125`) because `localhost/hull-jade:latest` is absent and the localhost registry refused the connection. |
| Reference renderer, `--check --target ../hull-jade --tag hull-ref-17` | Passed. |
| `git diff --check` | Passed. |
| Strict spec validation of `container-setup` | Valid with no errors; keeps only the 4 pre-existing long-requirement warnings already on `main`. |
| `openspec validate --specs` | Passed, 15 items. |
| CI-equivalent packaging dry-run at adoption commit `76f654d15608b693ec81daabc723ef543403872a` | Passed (`--source-repository yarilc/hull-jade`, `--source-revision 76f654d15608b693ec81daabc723ef543403872a`, `sha256sum -c SHA256SUMS` OK). `Verified hull-jade-v1.1.0.tar.gz and hull-jade-v1.1.0.zip (88 files): identical trees, manifest complete, --hull-version and --hull-help passed`. |

Follow-up after closure:

- On WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-jade hull-ref-16 hull-ref-17` (pending).
- After rerunning `--hull-advanced-setup` on a real host alongside another adopted wrapper (pending): confirm distinct `io.hull.product=hull-jade` image IDs and matching wrapper tags in `podman ps`.

## Adoption of `hull-ref-16`: 2026-12-14

**Adopted.** `hull-core` tag `hull-ref-16`, commit `86ad198e8a977bd05f23b7e760fb37a5a2cbcad1`, from `hull-ref-15`. The copied files are `.github/scripts/package_release.py`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `setup/setup.py`, `tests/test_release_packaging.py`, `tests/test_setup.py`. The `tests/test_reference_copy.py` manifest moved to the tag.

**Evidence.** The [reference validation](https://github.com/yarilc/hull-core/blob/86ad198e8a977bd05f23b7e760fb37a5a2cbcad1/docs/validation.md#release-hull-ref-16-2026-12-14) holds the results of the shared tests that use the fixture profiles. The adoption checklist used map SHA-256 `0ef556f5255e45fa60e794d8efad6eff0e90dae73c8b413eccfaff527ed5096e`.

**Guide edits** in `docs/setup.md`:

- The "Tags of earlier runs" paragraph and its code block are replaced with the reference text, from "Wrappers share images." through the untag warning.
- The abandoned-candidate sentence now lists the runtime, engine, proxy and toolchain tags, including those added to reused images.
- "proxy references are immutable IDs" now reads "proxy, engine and toolchain references are immutable IDs", as in the reference, so that it agrees with the copied text.

The plan's `migration:` line for `docs/setup.md` is gone.

**Specs.** The archived change `2026-12-14-adopt-hull-ref-16` synced into the main specs the two `container-setup` requirements of `protect-shared-setup-images` and the `shared-launcher` analyzer-pin requirement of `align-toolchain-docs-and-pssa-pin`.

**Session.** Linux `aarch64`, Python 3.11.2, workspace-mounted test storage. Two Haiku sub-agents ran prepared scripts, and each report was checked against its log:

- one ran the unit triad, `legacy-names.py`, the render check and `git diff --check`;
- the other ran the runner modes and the PowerShell check serially, on the shared session engine.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 61 tests, one skipped. The skipped test is `test_protected_path_and_writable_overlap`, which needs `HULL_TEST_STATE_ROOT`. The sibling check at `hull-ref-16` passed. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable (exit `125`) because `localhost/hull-jade:latest` is absent and the localhost registry refused the connection. |
| `bash tests/run-runtime.sh --wrapper` | Unavailable (exit `125`) because `localhost/hull-jade:latest` is absent and the localhost registry refused the connection. |
| Reference renderer, `--check --target ../hull-jade --tag hull-ref-16` | Passed. |
| `git diff --check` | Passed. |
| `bash ../hull-core/tools/powershell.sh .` | Passed. PSScriptAnalyzer 1.25.0, from the registered `powershell` toolchain image, reported nothing, and the 78 shim cases passed. |
| Strict spec validation of `container-setup` and `shared-launcher` | Valid, with no errors. `container-setup` keeps the 4 long-requirement warnings that were already on `main`; `shared-launcher` has no warning. |
| `openspec validate --specs` | Passed, 14 items. |
| CI-equivalent packaging dry-run at the adoption commit `fd3b06195fcfd01b9ddee93534e287b0e63f2837` | Passed. Both archives were built with `--source-repository yarilc/hull-jade` and `--source-revision` set to the adoption commit, and `sha256sum -c SHA256SUMS` passed. `--verify-archives` found 88 files in identical trees with a complete manifest, and `--hull-version` and `--hull-help` passed. |

Follow-up after closure:

- On WSL or the native Linux host, from hull-core: `bash tools/adoption-run.sh ../hull-jade hull-ref-15 hull-ref-16` (pending).
- After setup runs again from this checkout (pending):
  - check that the recorded proxy and toolchain images carry the new release's `setup-<release>` tag;
  - check that the guide's listing prints no tag that a `setup.json` names or records.

## Node.js 22.24.0 runtime base (2026-12-10)

The root `Containerfile` pins the multi-platform index `sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070`. The Docker Registry configs for `linux/amd64` and `linux/arm64` both report Node.js 22.24.0.

The credential-free `python3 -B -m unittest tests.test_image_pins tests.test_alignment tests.test_reference_copy` run passed **44 tests**. The shared base digest was the only change in the root recipe.

The synthetic stale-image case `test_image_freshness_and_build_arguments` passed with a private executable fixture directory on the workspace mount. It verifies stale-image rejection and the maintenance build arguments.

The Linux arm64 session exposes its rootless Podman service over TCP. `HULL_JADE_NETWORK=unrestricted HULL_JADE_MAINTENANCE=1 ./hull-jade.sh --hull-build` exited before the pull because the launcher requires local Podman or a same-host Unix socket. The local engine probe also lacked subordinate UID/GID mappings and writable CNI configuration. On a supported host, repeat the maintenance rebuild and verify `node --version` reports `v22.24.0`, then run `bash tests/run-runtime.sh` (including image smoke) and `bash tests/run-runtime.sh --qualification` for the supported restricted modes.

## Adoption of `hull-ref-15` (2026-12-10)

Adopted `hull-core` commit `c16ab0d4b013739314ed63e83b72dedc8f7f7211` from `hull-ref-14`.
The copied files are `.github/scripts/package_release.py`, `setup/netlog.py`,
`tests/test_netlog.py` and `tests/test_release_packaging.py`. The manifest checks
all shared files against the reference. The
[reference validation](https://github.com/yarilc/hull-core/blob/c16ab0d4b013739314ed63e83b72dedc8f7f7211/docs/validation.md#release-hull-ref-15-2026-12-10)
holds the results for shared tests and both fixes. The adoption checklist used
map SHA-256 `1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4`.

The working session used Python 3.11.2 and executable workspace-mounted test
storage. The runtime modes ran serially through the session's Podman setup.
The rendered guides and Codex profile agree with the shared reference.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed, 61 cases with one skip. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| Reference renderer with `--check --target ../hull-jade --tag hull-ref-15` | Passed. |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable (exit `125`) because `localhost/hull-jade:latest` was absent and the localhost registry refused the connection. |
| `bash tests/run-runtime.sh --qualification` | Unavailable (exit `125`) because `localhost/hull-jade:latest` was absent and the localhost registry refused the connection. |
| `bash tests/run-runtime.sh --wrapper` | Unavailable (exit `125`) because `localhost/hull-jade:latest` was absent and the localhost registry refused the connection. |
| `bash tests/run-runtime.sh --network` | Unavailable (exit `125`) because `localhost/hull-jade:latest` was absent and the localhost registry refused the connection. |

Follow-up after closure:

- Run `bash tools/adoption-run.sh ../hull-jade hull-ref-14 hull-ref-15` from the reference checkout on native Linux or WSL with the prepared images and supported rootless Podman service.

## Adoption of `hull-ref-14`: 2026-12-10

Copied from `hull-core` tag `hull-ref-14` (commit `c088844`): `.github/workflows/ci.yml`.
The `tests/test_reference_copy.py` manifest moved to the tag (`checklist map: tools/test-areas.json sha256 1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4`).

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 61 tests (60 passed, 1 skipped, 0 failed). The reference-copy suite passed 5/5, including `test_sibling_checkout_at_the_reference_tag_matches`, which reads the tagged tree from `hull-core`. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed (0 findings). |

Follow-up after closure:

- on WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-jade hull-ref-13 hull-ref-14`: pending

## Adoption of `hull-ref-13`: 2026-12-09

Copied from `hull-core` tag `hull-ref-13` (commit `48971b7`): `launcher/core.sh`, `launcher/macos/entry.py`, `launcher/windows/core.ps1`, `network/control.py`, `network/mirror.py`, `network/mirror_policy.py`, `network/proxy.py`, `network/qualification_records.py`, `network/session.py`, `setup/common.py`, `setup/launch.py`, `setup/mirrors.py`, `setup/toolchains.py`, `tests/fake_podman.py`, `tests/fixtures/agent/launcher.sh`, `tests/fixtures/agent/profile.json`, `tests/fixtures/shell-agent/launcher.sh`, `tests/fixtures/shell-agent/profile.json`, `tests/sandbox_profile.py`, `tests/test_alignment.py`, `tests/test_dependency_mirror.py`, `tests/test_launcher.py`, `tests/test_macos_launcher.py`, `tests/test_mirror_profiles.py`, `tests/test_network_policy.py`, `tests/test_release_packaging.py`, `tests/test_session.py`, `tests/test_setup.py`, `tests/test_tls_proxy.py`, `tests/test_toolchains.py`, `tests/windows/shim_tests.ps1`, `network/hull-fetch`, `setup/acl.py`, `setup/family-paths.json`, `setup/netlog.py`, `tests/fixtures/agent/help.txt`, `tests/fixtures/agent/help/acl.txt`, `tests/fixtures/agent/help/main.txt`, `tests/fixtures/agent/help/mirror.txt`, `tests/fixtures/agent/help/netlog.txt`, `tests/fixtures/agent/help/toolchain.txt`, `tests/fixtures/shell-agent/help.txt`, `tests/fixtures/shell-agent/help/acl.txt`, `tests/fixtures/shell-agent/help/main.txt`, `tests/fixtures/shell-agent/help/mirror.txt`, `tests/fixtures/shell-agent/help/netlog.txt`, `tests/fixtures/shell-agent/help/toolchain.txt`, `tests/test_acl.py`, `tests/test_netlog.py`.
The `tests/test_reference_copy.py` manifest moved to the tag. Checklist map: `tools/test-areas.json` sha256 `1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4`.

Wrapper-owned migrations on `adopt-hull-ref-13`: the `agent_help` text moved verbatim to `agent/help.txt` and `help/` was rendered again; OpenSpec was removed from `Containerfile`, with `OPENSPEC_VERSION`, the `@fission-ai/openspec` install and the `openspec --version` check gone, and the pinned Codex install and its optional `build-ca` CA trust kept. `tests/test_image_pins.py` and `tests/test_runtime.py` now assert that `openspec` is absent. This wrapper has no `tests/image-smoke.sh`; the image checks live in `test_image_pins.py` and `test_runtime.py`. `agent/readme-notes.md`, `docs/codex.md` and the rendered docs point at the OpenSpec toolchain. The local change was archived as `openspec/changes/archive/2026-12-09-adopt-hull-ref-13` (`+6`, `~13`, `-0` across seven main specs).

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed after a wrapper-owned fix: 61 ran, 60 passed, 1 skipped (`test_protected_path_and_writable_overlap`, needs `HULL_TEST_STATE_ROOT`). The first run had two failures: the new shared `setup/family-paths.json` names every product, which the wrapper's copy manifest also identifier-scanned; `tests/test_reference_copy.py` now skips that table, as the shared alignment test already does. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed (0 findings). |
| Offline schema 3 recipe check (`python3 <workspace>/.release-ref13-logs/schema3-check.py`) | Passed: a schema 3 recipe with clean state is accepted, and a `.config/acli/cache` state path is refused naming the Rovo Dev owner; 17 family reserved paths loaded from the adopted `setup/family-paths.json`. |
| `python3 -I ../hull-core/tools/render_docs.py --target . --tag hull-ref-13 --check` | Passed (exit 0), from `hull-jade`. |
| `python3 -I ../hull-core/tools/render_docs.py --target ../hull-jade --tag hull-ref-13 --check` | Passed (exit 0), from `hull-core`. |
| `git diff --check` | Passed. |
| `bash -n hull-jade.sh launcher/core.sh agent/launcher.sh tests/run-runtime.sh` | Passed. |
| `openspec validate adopt-hull-ref-13 --strict` | Passed before archiving: valid, 0 errors and 0 warnings. |
| `openspec validate --specs --strict` | Exit 1: 3 specs pass, 11 fail on 29 pre-existing long-requirement warnings (over 500 characters), 0 errors. The count is unchanged before and after the archive; the warnings are not caused by this change. |
| `openspec archive adopt-hull-ref-13 --yes` | Passed: archived as `openspec/changes/archive/2026-12-09-adopt-hull-ref-13`, main specs synchronized. |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_image_pins` | Passed: 9 ran, 9 passed. |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_wrapper` | 14 ran, 1 passed, 13 failed with `status=ineligible: ineligible restricted platform` (same 13 failures on an unmodified `main` export in this session); environment-caused, not change-caused. |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_setup_wrapper` | Passed after a wrapper-owned fix: 12 ran, 12 passed. The first run failed one case because the new shared help template renamed `Container options:` to `Session options:`; the test expectation was updated. |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_agent_profile` | Passed: 26 ran, 25 passed, 1 skipped (native protected ancestors). |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_release_packaging` | Passed: 3 ran, 3 passed. |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable in the session (exit 125): `localhost/hull-jade:latest` is absent and `podman` cannot pull from `localhost`; exact error below. |
| `bash tests/run-runtime.sh --qualification` | Unavailable in the session (exit 125): same reason as above. |
| `bash tests/run-runtime.sh --wrapper` | Unavailable in the session (exit 125): same reason as above. |
| `bash tests/run-runtime.sh` | Unavailable in the session (exit 125): same reason as above. |
| `bash tests/run-runtime.sh --network` | Unavailable in the session (exit 125): same reason as above. |

Exact runner error for all five modes: `Error: unable to copy from source docker://localhost/hull-jade:latest: initializing source docker://localhost/hull-jade:latest: fetching manifest latest in localhost/hull-jade: pinging container registry localhost: Get "https://localhost/v2/": dial tcp [::1]:443: connect: connection refused`. The toolchain image `localhost/hull-jade-guard-toolchain:development` is also absent.

Reference evidence: the shared fixture-only suites are not rerun here. Byte identity with the tag is enforced by the `tests/test_reference_copy.py` manifest, and their results are recorded in `hull-core/docs/validation.md`, section `Release hull-ref-13 / reference preparation (prepare-hull-ref-13, 2026-12-09)`. `tests/test_agent_profile`, `tests/test_alignment` and the runner modes above cover the wrapper's real profile, image and tests. The restricted-wrapper failures match an unmodified `main` export in this session, so they do not block closure.

Follow-up after closure:

- on WSL or the native Linux host, from hull-core: bash tools/adoption-run.sh ../hull-jade hull-ref-12 hull-ref-13: pending
- copy the Darwin dispatch from the reference Bash entry into the wrapper Bash entry, then verify setup and launch on Apple Silicon with rootless libkrun using the docs/macos.md checklist: pending
- on a Windows host, from hull-core: .\tools\windows-validate.ps1 -Checkout <the Windows checkout>, on Windows PowerShell 5.1: pending

## Adoption of `hull-ref-12`: 2026-12-08

Copied from `hull-core` tag `hull-ref-12` (commit `48fa126`): `network/qualify.py`, `tests/test_guard.py`, `tests/test_launcher.py`, `tests/test_qualification.py`, `tests/test_session.py`, `tests/test_setup.py`.
The `tests/test_reference_copy.py` manifest moved to the tag (`checklist map: tools/test-areas.json sha256 98170a496ecc4c568f3e1e2a5c36f96191a4026201c12871f3e9c4d0c5cad569`).

| Check | Result |
| --- | --- |
| `python3 -B -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 52 tests (51 passed, 1 skipped, 0 failed). |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed (0 findings). |
| `git diff --check` | Passed. |
| Targeted Podman unit tests (`localhost/al2023-systemd:1.0.0`, deep `HULL_TEST_TMPDIR`: `test_qualification`, `test_session`, `test_launcher`, `test_setup`) | Passed (9/9). |
| `bash tests/run-runtime.sh` (`--setup-runtime`, `--qualification`, `--wrapper`) | Unavailable in the session: `localhost/hull-jade:latest` and `localhost/hull-jade-guard-toolchain:development` are absent in the sandbox engine. |

Follow-up after closure:

- on WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-jade hull-ref-11 hull-ref-12`: pending

## Adoption of `hull-ref-5`: 2026-12-07

Copied from `hull-core` tag `hull-ref-5` (commit `30dc1a2`): `launcher/core.sh`, `launcher/engine/containers.conf`, `network/mirror.py`, `network/platform_check.py`, `network/proxy.py`, `network/qualify.py`, `tests/test_dependency_mirror.py`, `tests/test_platform.py`.

| Check | Result |
| --- | --- |
| `python3 -B -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 52 tests (51 passed, 1 skipped, 0 failed). |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed (0 findings). |
| `git diff --check` | Passed. |
| `bash tests/run-runtime.sh` (`--setup-runtime`, `--qualification`, `--wrapper`, default, `--network`) | Unavailable in the session: `localhost/hull-jade:latest` and `localhost/hull-jade-guard-toolchain:development` are absent in the sandbox engine. |

Follow-up after closure:

- on WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-jade hull-ref-4 hull-ref-5`: pending
- verify setup and launch on Apple Silicon with rootless `libkrun` using the `docs/macos.md` checklist: pending
- on a Windows host, from `hull-core`: `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>`, on Windows PowerShell 5.1: pending

## Adoption of `hull-ref-4`: 2026-12-07

Copied from `hull-core` tag `hull-ref-4` (commit `cffd940`): `launcher/macos/entry.py`, `launcher/windows/core.ps1`, `network/agent_profile.py`, `tests/test_agent_profile.py`, `tests/test_macos_launcher.py`.
Wrapper-specific Wave 2 alignment: Wired `NODE_EXTRA_CA_CERTS` from `build-ca` into `npm install` and passed `--ignore-scripts` for `@fission-ai/openspec`.

| Check | Result |
| --- | --- |
| `python3 -B -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 52 tests (51 passed, 1 skipped, 0 failed). |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed (0 findings). |
| `git diff --check` | Passed. |
| `bash tests/run-runtime.sh` (`--setup-runtime`, `--qualification`, `--wrapper`, default, `--network`) | Unavailable in the session: `localhost/hull-jade:latest` and `localhost/hull-jade-guard-toolchain:development` are absent in the sandbox engine. |

Follow-up after closure:

- on WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-jade hull-ref-3 hull-ref-4`: pending
- verify setup and launch on Apple Silicon with rootless `libkrun` using the `docs/macos.md` checklist: pending
- on a Windows host, from `hull-core`: `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>`, on Windows PowerShell 5.1: pending

## Adoption of `hull-ref-3`: 2026-12-07

Copied from `hull-core` tag `hull-ref-3` (commit `d86e0c6`): `launcher/core.sh`, `launcher/macos/entry.py`, `launcher/macos/guest.py`, `launcher/windows/core.ps1`, `network/agent_profile.py`, `network/guard.c`, `network/policy.py`, `network/relay.py`, `setup/common.py`, `setup/setup.py`, `setup/toolchains.py`, `tests/test_agent_profile.py`, `tests/test_alignment.py`, `tests/test_launcher.py`, `tests/test_macos_launcher.py`, `tests/test_network_policy.py`, `tests/test_setup.py`, `tests/test_toolchains.py`, `tests/windows/shim_tests.ps1`.
The `tests/test_reference_copy.py` manifest moved to the tag (checklist map `tools/test-areas.json` SHA-256 `85139f0882425b96bd06d0f75f257ac9a3650d982489aaa0488e06d7f8a61857`).

| Check | Result |
| --- | --- |
| `python3 -B -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 51 tests (50 passed, 1 skipped, 0 failed). |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed (0 findings after renaming `CODEX_RUNTIME_TESTS` to `HULL_RUNTIME_TESTS`). |
| `git diff --check` | Passed. |
| `bash tests/run-runtime.sh` (`--setup-runtime`, `--qualification`, `--wrapper`, default, `--network`) | Unavailable in the session: `localhost/hull-jade:latest` and `localhost/hull-jade-guard-toolchain:development` are absent in the sandbox engine. |

Follow-up after closure:

- on WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-jade hull-ref-2 hull-ref-3`: pending
- verify setup and launch on Apple Silicon with rootless `libkrun` using the `docs/macos.md` checklist: pending
- on a Windows host, from `hull-core`: `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>`, on Windows PowerShell 5.1: pending

## Provider setup guidance (hull-ref-2)

The wrapper adopts reference commit `ec1c785eb454e9fe041475868368a9ccf3d6ccc6`. The reference copy, alignment and agent profile modules ran 50 tests with one skip and zero failures. The generated documentation, legacy-name scan and diff checks passed. The Rocky Linux PTY setup run against the updated shared inputs recorded 12 passed.

The adoption checklist selected setup runtime, qualification, wrapper, default runtime and network. All five stopped before discovery because the required runtime image was unavailable. Runtime verification on a prepared host remains pending.

## Codex CLI 0.173.0 and OpenSpec 2.3.0 image pins (2026-12-06)

Change: `openspec/changes/pin-codex-0-173-0/`. Selects the newest stable npm
releases at least 72 hours old at the 2026-12-06 check (verified via
`npm view ... time --json` at `2026-12-06T03:27:16Z` and rechecked at
`2026-12-06T08:53:03Z`; 72-hour cutoff `2026-12-03T08:53Z`):

- `@openai/codex@0.173.0`: published `2026-12-02T02:23:00.683Z` (~102.5 h old
  at `08:53Z`; `0.174.0` at `2026-12-04T02:12:08.941Z` is ~54.7 h old, below
  the 72-hour window).
- `@fission-ai/openspec@2.3.0`: published `2026-12-02T23:50:10.174Z` (~81.0 h
  old at `08:53Z`).

The base image digest is unchanged:
`docker.io/library/node:22-bookworm-slim@sha256:4b150b48b4116e2a22f2c39cc27025fbf4f153e2078fd3b14d159fdb5c7279da`
(Node.js `v22.23.4`, satisfying OpenSpec's `>= 22.20.0` requirement, and Python
`3.11.2`). No shared launcher file, `agent/launcher.sh`, or rendered doc
changed.

| Image | Image ID | Reported Codex CLI | Reported OpenSpec |
| --- | --- | --- | --- |
| Baseline (`localhost/hull-jade:latest` in fresh session engine) | Absent (no local `:latest` to tag `:previous`; host images untouched) | — (pinned `0.169.0`) | — (pinned `2.0.0`) |
| Updated (`linux/arm64`) | `c8411426de1b27126b0e9cdfe92f7d34e960051f3922cecb46f4883d236c1b13` | `codex-cli 0.173.0` | `2.3.0` |

Environment: Apple Silicon `hull` Podman Machine (Fedora 45, `aarch64`),
unrestricted session calling rootless Podman `6.2.0` (`netavark`, `cgroupfs`
inside the session engine). Because caller UID is `501` while
`/run/user/1000/podman/podman.sock` inside the engine is owned by UID `1000`,
`./hull-jade.sh --hull-build` (`HULL_JADE_NETWORK=unrestricted
HULL_JADE_MAINTENANCE=1`) and real-engine suites ran with `--userns=keep-id
--user 1000:1000`, disposable native Podman volumes, and a private `0700` tmpfs.
The wrapper build recorded `build-inputs-hash`
`56e25a2f6f99cb9c1b9f026ec59030c05cdb329f85de33580d388c58e910ddb7`. Both Debian
`URIs:` use `https://` and `/tmp/apt-bootstrap-ca.pem` is absent. Support images
reused cached layers: `localhost/hull-jade-guard-toolchain:development`
(`17def7afeae7...`) and `localhost/hull-jade-egress:local` (`c6cadce3fdd5...`).

### Controls (`--strict-config`), endpoint inventory, and documentation MCP

- **CLI flags:** `codex --yolo --version` and `codex --no-daemon --version` both
  exited 0 reporting `codex-cli 0.173.0`.
- **`codex exec --strict-config`:** all 10 provider overrides
  (`check_for_update_on_startup=false`, `analytics.enabled=false`,
  `feedback.enabled=false`, `otel.exporter="none"`, `otel.trace_exporter="none"`,
  `otel.metrics_exporter="none"`, `features.apps=false`, `features.plugins=false`,
  `features.remote_plugin=false`, `features.plugin_discovery_prefetch=false`)
  plus `sandbox_mode="danger-full-access"` were accepted both via `config.toml`
  and via `-c` flags (effective `sandbox: danger-full-access`, default model
  `gpt-6.2-sol`). Negative check `bogus_key_xyz = true` exited 1 with
  `unknown configuration field 'bogus_key_xyz'`.
- **Feature-flag observations (`codex features list`, informational for future hardening):**
  - `plugin_discovery_prefetch` is now marked `removed` (`false`), still accepted
    silently by `--strict-config`.
  - `features.daemon_updates = false` (`stable`, default `true`) is accepted by
    `--strict-config`; intentionally left out of `agent/launcher.sh` in this pure
    pin bump because restricted sessions already run with `--no-daemon`.
  - `apps`, `plugins`, and `remote_plugin` remain `stable` (`true`) and stay
    disabled by the wrapper's `-c` overrides.
- **Static HTTPS URL diff (`0.169.0` vs `0.173.0`, 8 large binaries each):**
  - `0.169.0`: 15 distinct OpenAI/ChatGPT hosts (`128` literal URLs).
  - `0.173.0`: 15 distinct OpenAI/ChatGPT hosts (`137` literal URLs).
  - **Added hosts:** none. **Removed hosts:** none.
  - All 15 hosts: `ab.chatgpt.com`, `api.openai.com`, `auth.openai.com`,
    `chatgpt.com`, `codex-cloud-backend.chatgpt.com`, `community.openai.com`,
    `developers.openai.com`, `gov.api.openai.com`, `gov.chatgpt.com`,
    `help.openai.com`, `learn.chatgpt.com`, `openai.com`,
    `persistent.oaistatic.com`, `platform.openai.com`, `www.openai.com`.
  - Required hosts are unchanged (`api.openai.com:443`, `auth.openai.com:443`,
    `chatgpt.com:443`, `developers.openai.com:443`); policy revision stays
    `openai-2026-11-11-v1` (`skip_specs: true`).
- **Documentation MCP (`openaiDeveloperDocs`) and untrusted workspace:**
  - From an untrusted directory (`/work/untrusted`), `codex mcp add
    openaiDeveloperDocs --url https://developers.openai.com/mcp` exited 0 and
    `codex mcp list` listed it `enabled`.
  - Under the loopback logging proxy (`--network=none`), `codex exec` with the
    10 provider `-c` overrides and a dummy `OPENAI_API_KEY` attempted only
    `developers.openai.com:443` (3 CONNECTs) and `api.openai.com:443` (11
    CONNECTs).
  - Through the real production proxy (`HULL_EXTERNAL_TESTS=1`),
    `test_real_documentation_mcp_through_the_production_proxy` passed:
    `developers.openai.com/mcp` was admitted under `openai-account` (`not
    denied`) and denied under `openai-api` (`denied`).
- **Dummy-key logging-proxy run (no MCP):** with the 10 provider `-c` overrides
  and dummy `OPENAI_API_KEY`, `codex exec` attempted **12 CONNECTs**, all
  strictly to `api.openai.com:443` and zero to any other host.

### Offline OpenSpec 2.3.0 round trip

Inside `localhost/hull-jade:latest` (`--network=none --read-only --cap-drop=all
--security-opt=no-new-privileges`), `openspec init --scope project --tools none`,
`openspec new change roundtrip-check` (with `skip_specs: true`),
`openspec validate --all --strict --json`, and `openspec list --json` all passed
offline without creating `/hull-home/.agents`.

### Upstream behavior notes

- **OpenSpec `2.1+` default global scope:** `openspec init` defaults to
  `~/.agents/skills/`, which sits on the ephemeral `/hull-home` tmpfs in
  shared-state mode (only `.codex` persists). Pass `--scope project` inside
  `hull-jade` sessions and decline global migration during `openspec update`.
- **Legacy model removal:** Codex `0.173.0` removes older GPT-5.6 Sol/Terra
  variants from default availability (mapping legacy threads forward; default is
  now `gpt-6.2-sol`).

### Checks

| Check | Result |
| --- | --- |
| Baseline (unchanged tree, private `0700` scratch): `test_image_pins`, `test_reference_copy`, `test_alignment`, `test_agent_profile`, `test_wrapper`, `test_setup_wrapper` | 85 ran: 72 passed, 13 failed (`RestrictedTests` `status=ineligible` because fake engine advertises `amd64` on `aarch64`, matching `hull-ref-1` baseline). |
| `tests.test_image_pins` (updated pins) | 9 passed in 0.082 s (all mutation tests rejected). |
| Post-change host unit shard (15 modules, private `0700` scratch) | 213 ran: 205 passed, 14 failure entries across 8 methods (the 13 baseline `RestrictedTests` + `test_trusted_paths_and_immutable_snapshot` `native bootstrap architecture mismatch`, all preexisting `amd64`-fixture-on-`arm64` findings). |
| Real-engine `test_network_runtime.py` (`uid 1000:1000`) | Parallel run: 10 ran, 8 passed (including `test_actual_codex_shell_tool_with_synthetic_responses_api` with Codex `0.173.0`, `test_codex_native_sandbox_fails_closed_under_the_guard`, `test_documentation_mcp_host_only_with_account_and_api_docs`; `policy=openai-2026-11-11-v1` digest `ca48fc73...`), 1 skipped (`HULL_EXTERNAL_TESTS=1`), 1 subtest timeout at 30 s under concurrent engine load. **Solo rerun (`HULL_EXTERNAL_TESTS=1`): both `test_cli_permission_modes_api_key_and_optional_controls_both_state_modes` and `test_real_documentation_mcp_through_the_production_proxy` passed (2/2 OK in 105.2 s) -> 10/10 passed.** |
| Real-engine `test_qualification.py` (`uid 1000:1000`) | **54 passed, 0 failed** in 104.3 s. |
| Real-engine `test_runtime.py` (`CODEX_RUNTIME_TESTS=1`, `uid 1000:1000`) | 17 ran: **16 passed**, 1 skipped (`SessionEngineTests`: no nested `hull-jade-engine:latest`), 1 failed (`test_tools_and_codex_sandbox_without_capabilities`: Codex `0.173.0`'s own sandbox printed `CODEX_SANDBOX_RAN` and `CODEX_SANDBOX_WRITE_DENIED`, while bare `bwrap --proc /proc --unshare-all` hit `Can't mount proc on /newroot/proc: Operation not permitted` inside the nested session engine). |
| Real-engine `test_setup_runtime.py` (`uid 1000:1000`) | 2 ran: 1 passed (`test_unrestricted_fresh_setup_and_shell`), 1 failed (`test_fresh_provider_new_terminal_rerun_offline_and_failed_update` stopped at expected nested-engine limitation: `the qualification container engine did not answer as a rootless engine`). |
| Real-engine `test_guard.py` (`HULL_GUARD_TESTS=1`, `uid 1000:1000`) | 26 ran: 23 passed, 1 skipped (`--guard-idle`), 2 preexisting environment/arch failures (`AF_VSOCK` `EPERM` in unguarded control; x86_64 syscall 41 returning `EFAULT` on `aarch64`). |
| `legacy-names.py`, `bash -n`, `git diff --check`, `openspec validate pin-codex-0-173-0 --strict` | Passed (exit 0). |
| `bash ../hull-core/tools/shellcheck.sh .` | 1 preexisting warning in untouched `launcher/core.sh:1381` (`SC2154`); 0 new findings. |

### Operator smoke test (2026-12-06)

The operator refreshed `hull-jade` on the Apple Silicon host and reported that a
live smoke test with the updated image succeeded.

### Follow-up

- Run `hull-jade --hull-setup` (or `--hull-qualify`) on any remaining hosts after pulling `main`.
- Run operator authenticated checks where not yet covered (ChatGPT device-code token refresh and real `OPENAI_API_KEY`).
- On native Linux/WSL `x86_64`, rerun `--setup-runtime`, `--guard`, and `test_tools_and_codex_sandbox_without_capabilities` outside a nested session engine.
- Consider Codex `0.174.0` and `-c features.daemon_updates=false` in a future change once `0.174.0` clears the 72-hour rule.

## Adoption of `hull-ref-1` (2026-12-05)

Adopted `sandbox-ref-58` through `hull-ref-1`, commit `e4a84058fdcea5df4059d3fb49b1bbb5c6efb9dd`, and renamed the wrapper to `hull-jade` (workspace change `rename-to-hull`). The propagation tool updated the changed shared files and moved the manifest to `hull-ref-1` with the `hull-core` sibling. The README and six guides match the tag's rendered output with the new profile, which declares the Codex CLI harness.

The checks ran in a Claude Code session on Linux aarch64 with independent Haiku subagents and private workspace scratch storage. Every report was checked against its log. The Rocky Linux 9 container and the runner attempts shared the session's Podman engine; the runner attempts stopped at their image preflight. The adoption checklist used map SHA-256 `85139f0882425b96bd06d0f75f257ac9a3650d982489aaa0488e06d7f8a61857`.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile tests.test_wrapper tests.test_setup_wrapper tests.test_image_pins` on the host (npm absent from `PATH`) | 85 tests: 72 passed, 13 failed. All 13 are `RestrictedTests` cases that stop at `status=ineligible`, because the session has no same-host Unix launch service. |
| Same modules on `main` (`63d8a55`, exported, `SANDBOX_` test variables) | 82 tests, the same 13 failures, and 2 skips (no siblings beside the export). The adoption adds no failure. |
| `tests.test_wrapper` and `tests.test_setup_wrapper` on Rocky Linux 9.8 (offline, named non-root user, private `/work`) | 26 tests: the same 13 platform failures; every setup case passed. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Before archiving, it reported only main specs, which this change's deltas rename. After the sync it passed (exit 0). |
| `python3 -I ../hull-core/tools/render_docs.py --target . --tag hull-ref-1 --check`, `bash -n`, `git diff --check`, `openspec validate adopt-hull-ref-1 --strict`, `openspec validate --specs` | Passed. |
| `bash tests/run-runtime.sh` modes `--setup-runtime`, `--qualification`, `--wrapper`, default and `--network` | Unavailable (125): `localhost/hull-jade:latest` is absent and cannot be built without the pinned base images. |

### Follow-up after closure

- On WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-jade sandbox-ref-58 hull-ref-1`: pending.
- On Apple Silicon, a first `--hull-setup` and a session: passed on 2026-12-06 (see the live session below). The rest of the host-side checklist of `docs/macos.md` is pending: refusal while `podman-machine-default` runs, machine auto-stop after the last session, abrupt-kill recovery, the sizing replacement prompt, host CA trust, and `offline` and `mirror` qualification.
- On Windows PowerShell 5.1, `tools/windows-validate.ps1` from `hull-core` and a first `--hull-install`: pending.

### Live session after closure (2026-12-06, read-only report written by the Codex session itself)

The session ran on the dedicated `hull` Podman Machine (Fedora 45, kernel `7.2.11-300.fc45.aarch64`, rootless `libkrun`) on Apple Silicon, created by the first `--hull-setup` after the rename. Up to three wrapper sessions shared it at once.

| Check | Result |
| --- | --- |
| Session | `hull-jade` session `sandboxes-1` (`2bbb6a7ae29d`), started 00:35 UTC on Linux arm64, running Codex CLI 0.169.0 and OpenSpec 2.0.0 in provider mode, with the approval bypass (`--yolo`). |
| Isolation and budgets | Hull guard active, read-only root, workspace writable through VirtioFS, and cgroup budgets of 4 CPUs, 6 GiB and 1024 processes. |
| Private engine | The rootless Podman 6.2.0 engine answered, holding the Rocky Linux 9 toolchain image and no child container. |
| Mirror selection | No `npm_config_registry`: the workspace still had `.sandbox-mirrors.json`, which the hull launchers ignore. It was renamed to `.hull-mirrors.json` for later sessions. |

## Adoption of `sandbox-ref-58` (2026-12-05)

Adopted `sandbox-container` tag `sandbox-ref-58` at
`f5385e6298e5230e365391285e6444a7a6636132` from `sandbox-ref-57`.
The manifest now pins eight updated shared files in the launcher, setup,
budget verification and fixture tests. The adoption regenerated the README and four guides
and updated Codex's setup documentation and wrapper-owned tests.
The shared fixture results are in the [reference release record](../../sandbox-container/docs/validation.md#release-sandbox-ref-58-2026-12-05).

The propagation checklist used map SHA-256
`f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b`.
Host checks used Linux aarch64, Python 3.11.2, Podman client 4.3.1 and separate
private workspace scratch directories. Runner attempts stopped before an
engine started.

| Check | Result |
| --- | --- |
| `python3 -B -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | 47 passed with private `SANDBOX_TEST_TMPDIR` and `SANDBOX_TEST_STATE_ROOT`. The Bash and PowerShell entries also matched the tag byte for byte. |
| `python3 -B -m unittest -v tests.test_setup_wrapper` | 12 passed. |
| `python3 -B -m unittest -v tests.test_wrapper` | 14 tests. The fake engine advertises amd64 on an aarch64 host, which caused 13 failing cases or subcases on both the adoption and `main`. |
| Host `tests.test_wrapper` with the fake architecture matched to the host | 14 tests with 9 failing cases or subcases. The remaining cases succeeded. The failures were identical on `main` and came from `AF_UNIX` socket creation denied by the session. |
| `python3 -IB ../sandbox-container/tools/propagate.py --checklist . sandbox-ref-57 sandbox-ref-58` | Passed. Returned the manifest tests and the five runner modes below. |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable. Podman exited 125 before discovery. |
| `bash tests/run-runtime.sh --qualification` | Unavailable. Podman exited 125 before discovery. |
| `bash tests/run-runtime.sh --wrapper` | Unavailable in the containerized runner. Podman exited 125 before discovery. See the host wrapper results above. |
| `bash tests/run-runtime.sh` | Unavailable. Podman exited 125 before discovery. The default agent cgroup and explicit 512-task sandbox / 460-task engine fallback cases await a live run. |
| `bash tests/run-runtime.sh --network` | Unavailable. Podman exited 125 before discovery. |
| Static and planning checks | Diff whitespace check, Bash syntax, host Python compilation, parsing with Python 3.9 grammar, tagged render check and strict OpenSpec change validation passed. |

Podman could not start the listed modes because the remote client received `operation not permitted` while connecting to the Unix socket.

The operator confirmed successful testing of the adopted Codex sandbox on 2026-12-05.

Follow-up after closure

- WSL or native Linux. Run `bash tools/adoption-run.sh ../codex-container sandbox-ref-57 sandbox-ref-58` from `sandbox-container`. Measure the default engine cgroup and the process rlimit fallback on supported hosts.
- Apple Silicon. Verify both sizing questionnaires, manual replacement guidance and the private engine limits with an image toolchain.
- Windows PowerShell 5.1. Verify both WSL setup modes and run `tools/windows-validate.ps1`.

## Environment

Checks for `align-container-sandbox-boundaries` on 2026-11-01 ran as UID/GID
1000:1000 inside the Codex container on Linux x86_64, WSL2 kernel
6.6.87.2-microsoft-standard-WSL2. Python was 3.11.2 and the installed Podman
client was 4.3.1. The checkout was on v9fs; wrapper test fixtures used private
`/tmp` storage backed by tmpfs. No real Codex credentials were used or read.

## Passed checks

- `python3 -B -m unittest discover -s tests -p test_wrapper.py -v`:
  **21 tests passed**, including parameterized rejection matrices. These are
  wrapper checks against synthetic Podman, not real container execution.
- `bash -n codex-container.sh tests/run-runtime.sh`: passed.
- `git diff --check` and whitespace checks on the new text files: passed.
- `openspec validate align-container-sandbox-boundaries --strict`: passed.
- `openspec validate --specs --strict`: all three existing main specs passed.
- The runtime pseudo-terminal helper was exercised against real interactive
  Bash with synthetic output and exit code 23; both were preserved. This
  checks terminal plumbing only, not Podman attachment or filesystem isolation.

Wrapper coverage includes launch-engine failures before image operations,
local/explicit Unix contexts, unsupported connections, help without Podman or
state creation, explicit build/image selection, state creation and existing
state rejection, relative/symbolic paths and spaces, creation-mask scoping,
exact delegation opt-in and independent YOLO combinations, selected socket
precedence, service query errors, host-side path remapping, argument boundaries,
and preservation of workspace, read-only-root, identity, and temporary mounts.

Inaccessible state and socket paths were exercised with real Unix mode changes
as a non-root user. Wrong state ownership was simulated through a controlled
`stat` fixture; no real cross-user ownership check is claimed. A separate
metadata fixture simulated a filesystem reporting permissive modes after
creation; this verifies rejection logic, not behavior of every Windows mount.

## Runtime checks not completed

Without opt-in, `python3 -B -m unittest discover -s tests -p test_runtime.py -v`
reported five intentionally skipped tests. These are not passed runtime checks.

With `CODEX_RUNTIME_TESTS=1`, the suite failed in its prerequisite check before
running any test:

```text
Error: command required for rootless mode with multiple IDs: exec: "newuidmap": executable file not found in $PATH
```

A direct explicit query to `unix:///run/podman/podman.sock` also failed because
that socket is not exposed to this session. `CONTAINER_HOST` was unset. The
available local Podman client therefore cannot supply the required rootless
runtime, and a usable same-host rootless service must be exposed before
finishing integration verification. No image build/startup result is claimed.

The following implemented runtime checks remain unverified against a real
engine, leaving tasks 4.1 and 4.2 open:

- External-sentinel exclusion, actual read-only image enforcement, mapped file
  ownership, and native `codex --version` in the image.
- Persistent `.codex` and reset of `/tmp`, `/var/tmp`, `/run`, and home outside
  `.codex` after container recreation.
- Linked Git worktrees and host-side child-container workspace binds.
- A same-host containerized caller with a remapped socket and host-absolute
  workspace/state mounts.

The disposable-volume runner in `tests/run-runtime.sh` is provided for private
native Linux test storage and environments lacking host Python. It could not
be executed here without that service. Follow the README verification commands
once a usable same-host socket is available, then update this record with the
actual engine, image version, and results before completing the remaining tasks.
Do not interpret Antigravity's validation record as evidence for this wrapper.

Linux arm64, SELinux enforcing behavior, and Codex's internal command sandbox
were not verified. ShellCheck was not installed; Bash syntax checks passed.
No custom seccomp profile, added capability, privileged mode, or nested daemon
was used to bypass the environment limitation.

## Archive disposition

On 2026-11-01, after receiving the 12/14 completion report and runtime
limitations, the user requested specification synchronization, archiving,
and a commit. The change was archived with tasks 4.1 and 4.2 still unchecked;
this disposition does not convert unavailable runtime checks into passes.
The main specifications were synchronized with both deltas and validated.
The remaining real-engine verification can be resumed in a subsequent change
when a same-host rootless service is available.

## Session lifecycle hardening: 2026-11-01

The `harden-container-session-lifecycle` verification used UID/GID 1000:1000,
a Podman 4.3.1 client, and a reachable Linux amd64 rootless Podman 4.9.3
service through an explicit same-host Unix `CONTAINER_HOST`. The service
reported rootless `true` and service-remote `true`. Unlike the earlier session
above, this session had the service socket exposed. Runtime state and projects
used a disposable native Linux Podman volume through `tests/run-runtime.sh`.
No actual Codex credentials were used or read.

The initial directly enabled runtime command used the checkout's default
`.test-state` and failed all ten tests in setup because that filesystem
reported mode 0777 instead of the requested 0700. No session behavior was
verified by that attempt. The documented native-volume runner resolved this
storage limitation without weakening state privacy checks.

The first native-volume run passed nine tests and exposed an additional
Podman stop grace period during forced cleanup of a TERM-ignoring application.
The wrapper now uses `rm --force --ignore --time 0` after its own grace period,
avoiding Podman's default ten-second stop wait. The focused real-engine signal
test then passed, including cleanup isolation and absence of residual session
containers.

Production image construction with the new `.containerignore` succeeded using
cached layers and a disposable validation tag, which was removed afterwards.
The resulting image ID was
`2a57f466c2effa654dcaafc516851072f4c8b36dadd2b07e90f095330b69c75f`.
This verifies the unchanged Containerfile still builds with the reduced context;
it does not claim a fresh package installation. The separate context regression
uses a no-cache disposable build with dummy root and nested sensitive files,
an unknown file, and a nested Containerfile, proving those inputs are excluded.

The synthetic wrapper suite covers checked all-container naming, decimal bounds
and leading zeroes, collision recovery and exhaustion, creation/inspection/build
errors, full-ID cleanup and diagnostics, pending creation signals, TERM/INT/HUP
in both entrypoint modes, ignored signals, failed/stalled control calls, bounded
client termination, application exit 125, all four stdin/stdout terminal
combinations, pipe/file input and EOF, exact tmpfs options, and the preexisting
engine, state, delegation, and workspace contracts.

The real-engine suite additionally checks competing wrapper starts with a
stopped `-08` container, distinct reserved names, actual TERM/INT/HUP delivery,
forced cleanup for a TERM-ignoring application, unrelated-container survival,
application exit 125, PTY and redirected input, tmpfs capacity and permission
inspection, executable temporary files, `/run` exhaustion, persistent state,
ephemeral reset, root filesystem protection, mapped ownership, real worktrees,
child binds, and a containerized caller with a remapped Unix socket.

Local engine execution without `CONTAINER_HOST` remains unavailable in this
container: `podman info` fails because `newuidmap` is not installed. The real
results cover explicit Unix service execution, not the local engine path.
Linux arm64, SELinux enforcing behavior, and Codex's internal command sandbox
remain unverified. SIGKILL, host failure, and service loss cannot guarantee
owned cleanup. Earlier archived task states are historical and are not changed
by this run.

Final checks after the forced-removal correction:

- `python3 -B -m unittest discover -s tests -p test_wrapper.py -v`:
  **33 tests passed** in 62.802 seconds, using synthetic Podman responses.
- `bash tests/run-runtime.sh`: **10 real-engine tests passed** in 36.547
  seconds with disposable native Linux volume storage. The runner removed its
  volume, temporary context-test image, and fixture containers; no residual
  session-test containers or validation image tags were found afterwards.
- `bash -n codex-container.sh tests/run-runtime.sh`: passed.
- `git diff --check` and whitespace checks on new planning and ignore files:
  passed.
- `openspec validate harden-container-session-lifecycle --strict`: passed.
- `openspec validate --specs --strict`: all three existing main specs passed;
  delta synchronization is a later workflow action.

### Archive disposition

On 2026-11-01, the completed `harden-container-session-lifecycle` change was
synchronized and archived at
`openspec/changes/archive/2026-11-01-harden-container-session-lifecycle/`
with all 19 tasks complete. Synchronization created `container-image` with
four requirements and `container-session` with seven requirements, and added
two requirements to `runtime-filesystem`, preserving its existing requirements.
All five resulting main specs passed strict validation, and every added
requirement and scenario was compared with its delta before archival.

## Runtime validation and temporary storage: 2026-11-01

The `tighten-runtime-validation-and-temp-storage` checks used a Podman 4.3.1
client and a Linux amd64 rootless Podman 4.9.3 service through an explicit
same-host Unix connection. The service reported rootless `true` and
service-remote `true`. Runtime fixtures used disposable native Linux volume
storage through `tests/run-runtime.sh`, preserving host absolute paths and
private test state. No actual Codex credentials were used or read.

Endpoint regressions verify that `unix://`, `unix:///`, longer slash-only
forms, and relative paths are rejected without any Podman call in Codex and
shell modes, including explicit builds. Valid absolute paths, including a
path with spaces and repeated leading slashes, remain supported. Existing
synthetic local-engine and explicit-Unix checks also pass.

Exact-byte response fixtures distinguish no final LF, one normal final LF,
and extra trailing blank records. Both verification endpoints reject extra
leading/interior/trailing records, invalid fields, CR characters, and failed
queries that emit valid-looking output before image operations or state
creation. The normal two-record delegated format and a host socket path
containing spaces are retained. Existing print-based fixtures remain covered.

YOLO regressions cover mixed-case enabled and disabled values, numeric values,
empty and unset behavior, invalid and whitespace-padded values, both entrypoint
modes, argument boundaries, explicit native `--yolo` with a disabled environment
switch, read-only/workspace mounts, and exact delegation opt-in independently
of YOLO normalization. Help, README, and repository guidance document these
values and the endpoint/response boundaries.

Synthetic creation arguments confirm `/var/tmp` uses
`rw,exec,nosuid,nodev,mode=1777,size=512m` across session, delegation, and YOLO
settings. Real statvfs and mode checks confirm its 536870912-byte capacity,
mode 1777, nosuid/nodev flags, and execution support. A temporary executable
runs successfully and disappears on the next session, where the capacity and
execution policy are checked again. Existing `/run` exhaustion, other temporary
locations, workspace, persistent state, and lifecycle checks continue to pass.
Documentation now states all three capacities: `/tmp` and `/var/tmp` at
512 MiB each and `/run` at 32 MiB. Ephemeral home has no explicit cap; the
capacities are not reserved memory or a total container memory limit.

Final results:

- `python3 -B -m unittest discover -s tests -p test_wrapper.py -v`:
  **39 synthetic tests passed** in 98.648 seconds, including parameterized
  endpoint, response, YOLO, and mount cases.
- `bash tests/run-runtime.sh`: **10 real-engine tests passed** in 37.248
  seconds, including host service delegation, socket remapping, stdin/TTY
  behavior, concurrent names, signals, cleanup, worktrees, storage, and
  build-context filtering.
- `bash -n codex-container.sh tests/run-runtime.sh`, `git diff --check`, and
  strict validation of `tighten-runtime-validation-and-temp-storage`: passed.
- `openspec validate --specs --strict`: all five current main specs passed;
  synchronization of this change's three deltas remains a later workflow step.

Actual local-engine execution without a Unix service endpoint was not repeated
in this run; the real results cover explicit same-host Unix execution. Linux
arm64, SELinux enforcing behavior, and Codex's internal command sandbox remain
outside the verified coverage. A fresh production image build was unnecessary
because image packages and build inputs were unchanged. No runtime resource
limit was weakened to execute these tests.

### Archive disposition

On 2026-11-01, `tighten-runtime-validation-and-temp-storage` was synchronized
and archived at
`openspec/changes/archive/2026-11-01-tighten-runtime-validation-and-temp-storage/`
with all ten tasks complete. Synchronization added one YOLO requirement to
`container-session`, added two response/documentation requirements and updated
the Unix endpoint requirement in `podman-access`, and updated both temporary
storage capacity/documentation requirements in `runtime-filesystem`. Existing
unaffected requirements and scenarios were preserved. Every added or modified
block was compared with its delta, and all five main specs passed strict
validation before archival. `todo.md` remains excluded by `.gitignore`.

## Bounded interrupted creation (2026-11-01)

Change: `bound-interrupted-container-creation`.

Real-engine regression verification used `bash tests/run-runtime.sh` against
same-host Linux rootless Podman, with disposable native Linux volume storage,
private application state, and no Codex credentials. All 10 runtime tests passed
in 59.071 seconds. Coverage includes concurrent reservation alongside a stopped
container, signal delivery and owned cleanup, an application ignoring TERM,
exit 125, nonterminal input and PTY handling, persistent and ephemeral storage,
mount boundaries, linked worktrees, child-container binds, and a containerized
caller with a remapped service socket. The existing runtime image was reused;
the Containerfile and dependencies did not change. Build-context verification
ran through its disposable verification image as part of the runtime suite.

These are real-engine regression results, not an injected engine hang or outage.
Permanent creation stalls, late CID publication, invalid identities, and client
reaping failure are exercised separately with synthetic Podman responses and
fault injection. Cancellation of a local client cannot establish that an
engine-side create request stopped; unknown outcomes still require explicit
engine inspection.

Focused final checks passed for a stopped (SIGSTOP) creation client, complete
CID validation including NUL/CR/extra-record rejection, and failed or stalled
owned removal. The SIGSTOP regression confirms stopped children remain tracked
until cancellation instead of reaching an unconditional live-child wait.
A separate real-engine signal/owned-cleanup rerun passed after the final child
tracking change (1 test, 13.556 seconds). A shell fault-injection check exercises
the production reaping helper with a client still reported present after KILL;
it verifies the PID diagnostic and absence of an unconditional wait, without
creating a real uninterruptible process.

Final validation commands passed:

- `bash -n codex-container.sh`.
- `git diff --check`.
- `python3 -B -m unittest discover -s tests -p test_wrapper.py -v`: all
  43 tests passed, including 18 permanent-stall signal/mode combinations,
  seven invalid-identity/control-failure cases, successful bounded creation
  reconciliation, repeated mixed signals, the stopped-client regression, and
  the unreapable-client fault injection. Permanent-stall fixtures never receive
  a release; tests assert elapsed bounds, client disappearance, no application
  start or retry, full-ID-only removal, and private bookkeeping cleanup.
- `openspec validate bound-interrupted-container-creation --strict`.
- `openspec validate --specs --strict`: all five main specifications passed.

The outstanding item in `todo.md` is closed.
There were no skipped or unavailable checks in the requested synthetic and
real-engine suites. No actual engine hang, outage, uninterruptible process,
SIGKILL recovery, or new production image build is claimed.

### Archive disposition

On 2026-11-03, `bound-interrupted-container-creation` was synchronized and
archived at
`openspec/changes/archive/2026-11-03-bound-interrupted-container-creation/`
with all nine tasks complete. The `container-session` main specification gained
one requirement for bounded interrupted creation and updated its owned-cleanup
and session-documentation requirements. All added and modified requirement
blocks were compared with the delta, preserving unaffected requirements and
existing scenarios. Strict change validation, all five main specifications,
Bash syntax, and whitespace checks passed before archival.

## Common specification names: 2026-11-09

The OpenSpec capabilities were renamed to the scheme shared by the five wrappers (Wave 1, `sandbox-ref-2`). Requirements and scenarios are unchanged; only directory names and spec titles changed. Earlier sections and archived changes keep the names that were current at the time.

| Previous name | Current name |
| --- | --- |
| `container-image` | `runtime-image` |
| `podman-access` | `container-podman-access` |
| `runtime-filesystem` | `container-isolation` |

`openspec validate --specs` passed: 5 specs, 0 failures.

## Session hardening baseline (B01–B05): 2026-11-09

Change `harden-session-baseline` (Wave 2), ported from the `claude-container`
reference at tag `sandbox-ref-2`. Host: WSL2 x86_64, kernel
6.6.87.2-microsoft-standard-WSL2, rootless Podman 4.9.3 with cgroup v2. No
credentials or model requests were used.

Pre-change baseline with image `4a7d79663415` (Codex CLI 0.167.0, OpenSpec
1.16.0, unpinned): capability sets 0 except bounding `00000000800405fb`,
`NoNewPrivs` 0, `memory.max` `max`, `pids.max` 2048 (engine default),
`cpu.max` `max 100000`. Git, Bubblewrap, Codex's own Linux sandbox and the
delegated Podman client (rootless `podman info` and a child container) worked.

After the change, image `9f6940596ca5` built from the pinned recipe: base
`docker.io/library/node:22-bookworm-slim@sha256:4b150b48b4116e2a22f2c39cc27025fbf4f153e2078fd3b14d159fdb5c7279da`
(the same digest as `sandbox-ref-2`), `codex --version` `codex-cli 0.167.0`,
`openspec --version` `1.16.0`.

| Check | Result |
| --- | --- |
| `tests/test_wrapper.py` | Initial run in a runner container: 13 failures. 12 came from an assertion expecting `--security-opt` as a separate argument; 1 from the existing root-prefix test, which launched from `/` and is now refused. The assertion was corrected and the prefix test sets the exact override. Rerun: passed, 52 tests |
| `tests/test_image_pins.py` | Passed: 2 tests, including mutated recipes (tag-only base, `@latest`, unversioned package, version range, missing package) |
| `bash tests/run-runtime.sh` | Passed on the first run: 14 tests |
| Effective hardening | All capability sets 0, `NoNewPrivs` 1, private cgroup namespace; `memory.max`, `pids.max` and `cpu.max` matched 4 GiB/512/2 CPUs and 1536 MiB/256/1.5 CPUs, with and without delegation; 80 children with a 32-process budget failed as expected |
| Tools under hardening | Codex's own Linux sandbox ran a command and denied a workspace write under its default read-only policy; Bubblewrap, Git, OpenSpec and a delegated child container worked. No capability was added |
| Lifetime | `CODEX_CONTAINER_RUN_TIMEOUT=3` stopped `sleep 60`; the client returned 255, the notice was printed and the owned container was removed. An early `exit 7` returned 7 without a notice |
| Refused workspace | A launch with the workspace equal to `HOME` exited 1 before any engine operation |
| `bash -n`, `git diff --check`, `openspec validate harden-session-baseline --strict` | Passed |

The unit suites were run in a container on the host (`--tmpfs /tmp:exec`)
because the agent sandbox mounts `/tmp` `noexec` and its v9fs workspace cannot
bind Unix sockets; both limitations belong to the test caller, not the wrapper.
Not covered by this change: Python budget normalization, setup questions and
qualification binding, which arrive with the Wave 3 network port.

## Network egress port (`add-network-egress`): 2026-11-09

Reference: `claude-container` tag `sandbox-ref-2` (commit
`56a6f03216c49c78426fc7e9ced96c9fecc12685`). Measurements use
`localhost/codex-cli:latest` with `codex-cli 0.167.0`, run with `--network=none`
and a disposable `CODEX_HOME`; no credentials and no model requests.

### OpenAI host inventory and authentication (task 2.1)

Sources: the official authentication page
(`https://developers.openai.com/codex/auth`, redirected to
`https://learn.chatgpt.com/docs/auth`, read 2026-11-09) and a static scan of the
URLs in the installed `@openai/codex` 0.167.0 Linux x86_64 binaries.

| Item | Result |
| --- | --- |
| API key | `OPENAI_API_KEY` (also `CODEX_API_KEY` in the binary); requests go to `https://api.openai.com/v1/responses` |
| ChatGPT sign-in | Browser callback on `localhost:1455` (unusable in the container); device code with `codex login --device-auth` (documented as beta; it must be enabled in the ChatGPT security settings or workspace permissions) |
| Account hosts (candidates) | `auth.openai.com` (`/oauth/token`, `/oauth/revoke`, `/api/accounts` with the `/deviceauth/usercode` and `/deviceauth/token` paths) and `chatgpt.com` (`/backend-api/codex` model requests with account credentials) |
| Optional hosts seen, not allowed | `ab.chatgpt.com` (OTLP metrics), `persistent.oaistatic.com`, `developers.openai.com`, `github.com`, `registry.npmjs.org`, CDNs and plugin/MCP sites |
| CA trust | `CODEX_CA_CERTIFICATE`, falling back to `SSL_CERT_FILE` (documented) |

The documentation lists no required hosts. The account hosts stay candidates,
marked unverified in the policy, until the operator-run sign-in, request and
refresh check.

### Optional-traffic controls (task 2.2)

Each key was written to a disposable `config.toml` and loaded with
`codex exec --strict-config`; Codex 0.167.0 rejects unknown keys with
`unknown configuration field` (checked with `bogus_key_xyz` and
`analytics.bogus`), and accepted every key below. The wrapper passes them as
`-c` overrides, which take precedence over the writable `config.toml`.

| Traffic | Control | Status |
| --- | --- | --- |
| Update check | `check_for_update_on_startup=false` | Supported |
| Analytics | `analytics.enabled=false` | Supported |
| Feedback upload | `feedback.enabled=false` | Supported |
| OTEL export | `otel.exporter="none"`, `otel.trace_exporter="none"`, `otel.metrics_exporter="none"` | Supported |
| Connectors and remote plugins | `features.apps=false`, `features.plugins=false`, `features.remote_plugin=false`, `features.plugin_discovery_prefetch=false` | Supported |
| Remote MCP servers configured by the user | None that removes entries from `config.toml` | Missing; the proxy denies them |
| Provider-hosted web search | `web_search="disabled"` is accepted but is not set: the search runs at the provider, outside the local boundary | Documented |

No environment variable controls these settings, so `--container-shell` gets
no overrides; any `codex` started from that shell is still limited by the guard
and the proxy.

### Protected `-c` precedence (task 5.5)

Measured with `codex features list` and `features.apps` (default `true`):
`-c features.apps=false` gives `false`; `-c features.apps=false -c
features.apps=true` gives `true` (the last `-c` wins); a `config.toml` setting
`apps = true` with `-c features.apps=false` gives `false`; `--enable apps` after
the override gives `true`. The protected overrides therefore beat the
agent-writable `config.toml`, while an operator `-c` or `--enable` placed after
them is an explicit operator choice and wins. A legacy `profile = "p"` key in
`config.toml` makes Codex refuse to load the configuration.

### Codex's own sandbox under the guard (task 2.3)

Measured through `codex-container.sh --container-shell` in `offline` mode, with
a disposable qualified installation, the production guard
(`abi3-seccomp-mux-v1`, ABI 3), no capabilities and no-new-privileges, in both
state modes:

| Path | Result |
| --- | --- |
| Default (`codex sandbox -- …`, Bubblewrap) | Fails before the command: `bwrap: loopback: Failed to create NETLINK_ROUTE socket: Operation not permitted` (the guard denies Netlink sockets) |
| `--enable use_legacy_landlock` | Fails before the command: `filesystem-restricted execution requires bubblewrap to isolate app-server sockets` |
| `bwrap --ro-bind / / --dev /dev true` directly | `Failed to make / slave: Operation not permitted` |

Neither inner path works, so design fallback 3 applies: in restricted modes
Codex runs with its own sandbox disabled (`--sandbox danger-full-access`,
`--yolo` or `CODEX_YOLO=1`) and the guard is the enforced boundary. The guard
was not changed. The baseline (unrestricted) measurement of 2026-11-09, where
Codex's sandbox works without the guard, still holds.
`test_codex_native_sandbox_fails_closed_under_the_guard` keeps this outcome as a
regression check.

### Executable temporary storage under the guard (task 2.4)

The guard validates that private `/tmp`, `/run` and `/var/tmp` are not host
binds; it does not require `noexec`. With Codex's layout (executable `/tmp` and
`/var/tmp` tmpfs, executable `/codex-home` tmpfs in shared mode or the bind of
`CODEX_CONTAINER_STATE_DIR` in isolated mode), the guard accepted the layout in
every restricted session of the runtime suites, and qualification passed in
both state modes. No shared file was changed.

### Shared copy and operator artifacts (tasks 1.1, 3.1–3.3, 4.1)

Environment: WSL2 `6.6.87.2-microsoft-standard-WSL2` x86_64, Landlock ABI 3,
Podman client 4.3.1 / server 4.9.3, Netavark, same-host Unix user service.

| Item | Result |
| --- | --- |
| Copy | `git archive sandbox-ref-2` of `network/`, `setup/diagnostics.py` and 21 shared tests; `diff -r` against the tag: no differences; 50 files in the `tests/test_reference_copy.py` manifest |
| `tests/test_reference_copy.py` | Passed: 5 tests, including an injected byte change, a missing and an extra file, and an injected `Codex` literal |
| `python3 -I network/agent_profile.py` queries | `CODEX_CONTAINER_NETWORK`, `io.codex-container.session` |
| Toolchain `localhost/codex-guard-toolchain:development` | Built from `network/guard-build.Containerfile`: ID `0b69ba43c894c4599fcfc0fa7b5e3c150ec26fcf7a2690e3c83708688ff9402c`, the measured reference toolchain |
| Guard | SHA-256 `0c647dfea75667a46a8cd4cc4dfea4ee3d10363752ea7ce5957162bacd6d7ec9`, identical to the latest `claude-container` build |
| Proxy `localhost/codex-egress:local` | ID `13adbfafd7bdc49393c142ecb7ede21ae6e1a7e4c1d842b1518078cdb5590621` (base pulled by digest under maintenance) |
| Runtime image `localhost/codex-cli:latest` | ID `a7633287914e893f995c981968c8a76eac31e7b914b512554e25ca2f3fa01487`, `codex-cli 0.167.0`; `/opt/sandbox-egress/relay.py` and `mux.py` match `network/` by SHA-256 (mode `0777` from the build context, as in the reference image; the image root is read-only at runtime) |
| `tests/test_image_pins.py` | Passed: 3 tests, including an injected `CODEX_VERSION` divergence naming both versions |
| `bash tests/run-runtime.sh --shared` | Passed: 133 tests, 27 skipped (real-engine checks, run by the modes below) |
| `--network-policy` | Passed: 14 tests |
| `--mux` | Passed: 26 tests |
| `--network-feasibility` | Passed: 1 test |
| `--guard` | Passed: 19 tests, 1 skipped (the 305-second idle check), including the three guarded multiplex checks through the Codex `test_network_runtime.py` fixture |
| `--guard-idle` | Passed: 1 test (idle provider channel resumes after 305 seconds) |
| `--qualification` | Passed: 18 tests: installed offline and provider qualification, missing, stale and unsafe reports, cancelled gates, concurrent atomic reports and the fixed probe that cannot run an application |

### Wrapper integration (group 5)

| Check | Result |
| --- | --- |
| `bash tests/run-runtime.sh --wrapper` | Passed: 64 tests. The 52 existing tests passed unchanged after adding `CODEX_CONTAINER_NETWORK=unrestricted` and `CODEX_CONTAINER_MAINTENANCE=1`; 12 new tests cover missing and invalid modes, delegation rejection, the maintenance gate, proxy acquisition, isolated home privacy and escapes, CA modes, offline and provider order and arguments, protected overrides and the API key, failed qualification, interrupted helpers and the qualification entry points |
| `bash tests/run-runtime.sh` | Passed: 14 tests (unrestricted lifecycle, delegation, YOLO, budgets, workspace, build-context exclusion with the relay inputs) |

### Restricted runtime acceptance (group 6)

| Mode | Result |
| --- | --- |
| `--network` | Passed: 21 tests in both state modes: offline and provider hardening, delegation grid, real proxy with CONNECT/SNI binding and certificate verification, mismatched SNI and denied authorities, proxy death and exhaustion, budgets (64 verified TLS connections: `memory.peak` 41607168 of 268435456, `pids.current` 68 of 128), concurrent policies and owned cleanup, interrupted creation, readiness binding, arguments/stdin/status/TTY through the guard, bootstrap failure, Windows-path workspace, stalled proxy cleanup, CLI permission modes, the API key only for `openai-api`, tampered bootstrap, unsafe policy and missing proxy image |
| Codex through the relay | `codex exec` with a synthetic Responses API on `localhost.localdomain:8443` (custom provider, `wire_api="responses"`, CA via `CODEX_CONTAINER_TRUST_HOST_CA`): the Rust client used `HTTPS_PROXY`, loaded `SSL_CERT_FILE`, completed TLS 1.3 after a HelloRetryRequest, streamed the response, ran the fixture's shell tool call (Unix sockets denied inside the tool) and finished the turn |
| Fixture certificate | Codex's rustls verifier rejected the first fixture certificate, a self-signed CA (`CA:TRUE`) used as the server certificate, while curl and Python accepted it; the per-agent fixture now generates `CA:FALSE` with `serverAuth` |
| Optional traffic in shell mode | With no overrides, Codex at startup tried `chatgpt.com`, `github.com`, `api.github.com` (plugin sync) and `ab.chatgpt.com` (metrics); all were `policy-denied` |
| Concurrency (task 6.4) | Two concurrent Codex provider sessions (suite) while `claude-container`'s `test_concurrent_policies_and_signal_cleanup_are_owned` ran at the same time (passed, 1 test): distinct labels and resources; afterwards no `io.codex-container.*` container, network or volume remained |
| Residual containers | The first suite run, before the certificate fix, left two `io.codex-container.session` containers: the harness killed the wrapper with SIGKILL after its 45-second timeout, the documented case where owned cleanup cannot run. They were identified by label and test volume and removed |

### Authenticated checks (operator-run)

Unavailable: no real OpenAI credentials or model requests are used by the
automated suites. Before declaring a profile verified, the operator runs in
`provider` mode, with a qualified installation:

| Check | Profile | Status |
| --- | --- | --- |
| `codex login --device-auth`, then one request | `openai-account` | Unavailable (not run) |
| Token refresh after expiry with saved credentials | `openai-account` | Unavailable (not run) |
| Streaming request with `OPENAI_API_KEY` | `openai-api` | Unavailable (not run) |

Denials recorded during these checks (`denials.jsonl` in the session runtime
directory) revise the account inventory under a new policy revision; the
allowlist is never broadened with wildcards.

### Final verification (task 7.4)

| Check | Result |
| --- | --- |
| `bash -n codex-container.sh tests/run-runtime.sh` | Passed |
| ShellCheck (`koalaman/shellcheck:stable`) | Only SC2015, SC2054 and SC2329, the same informational classes as the previous wrapper |
| `bash tests/run-runtime.sh --wrapper` | 64 tests: one run had 1 failure in `test_lifetime_argument_and_notice`, which passed when rerun alone; this is the known whole-second `SECONDS` granularity of the lifetime notice, unchanged by this change and tracked separately |
| `--shared`, default runtime mode | Passed: 133 tests (27 skipped, run by the modes), 14 tests |
| All runtime modes | Passed; see the tables above |
| `openspec validate add-network-egress --strict` | Passed |
| `git diff --check` | Passed |
| markdownlint (`davidanson/markdownlint-cli2`) | Remaining findings are table and code lines over 80 columns and the existing duplicate "Archive disposition" headings, as in the previous documents |

## Guided setup and restricted sandbox override (`add-container-setup`): 2026-11-09

Reference: `claude-container` tag `sandbox-ref-2`. Environment as in the
network egress port above.

### `sandbox_mode` override (task 3.1)

Measured with `codex-cli 0.167.0`, a disposable `CODEX_HOME` and the startup
banner of `codex exec` (no credentials, no model request):

| Input | Effective sandbox |
| --- | --- |
| `config.toml` `sandbox_mode = "danger-full-access"` with `--strict-config` | `danger-full-access` (key and value accepted) |
| `config.toml` `sandbox_mode = "bogus"` | Rejected: ``unknown variant `bogus`, expected one of `read-only`, `workspace-write`, `danger-full-access` `` |
| `config.toml` `read-only` plus `-c sandbox_mode="danger-full-access"` | `danger-full-access` (the protected override beats the writable file) |
| `-c sandbox_mode="danger-full-access"` then `exec --sandbox workspace-write` | `workspace-write` (a later operator flag wins) |
| `-c sandbox_mode="danger-full-access"` then `-c sandbox_mode="read-only"` | `read-only` (the last `-c` wins) |

### Wrapper and shared setup suites (tasks 2.1–2.3, 3.2)

| Check | Result |
| --- | --- |
| `bash tests/run-runtime.sh --wrapper` | Passed: 66 tests, adding the setup entry point and help precedence, the diagnostics filter (restart line reclassified to `level=info`, real errors kept, status preserved, unchanged without the filter) and the restricted `sandbox_mode` override |
| `bash tests/run-runtime.sh --setup` (shared `test_setup.py`) | First run: 6 failures in `test_managed_real_wrapper_admits_saved_modes_and_preserves_network_overrides`, which expects the shared wrapper wording `cannot query Podman`; the Codex wrapper message was aligned (`cannot query Podman or invalid engine response; …`). Rerun: passed, 63 tests. No shared file changed |
| `test_alignment.py` | Passed: 9 tests (identifier scan, inventory, wrapper/profile consistency, helper calls, no inline lifecycle, neutral paths) |
| `tests/test_reference_copy.py` | Passed: 56 manifest entries, including `setup/` and the two new shared tests |

### Setup acceptance (tasks 4.1–4.2)

| Check | Result |
| --- | --- |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests. Provider setup with CA trust, managed `--version` from a fresh environment through the guard (diagnostics filter applied), shell smoke, failed candidate update rolled back, offline rerun, relocated managed command, unrestricted setup and shell. Disposable `HOME`, installation and proxy image; no systemd change, credentials or model request |
| Provider setup transcript | Driven through a real pseudo-terminal with scripted answers (`tests/test_setup_runtime.py` harness), disposable `HOME`, account method, login declined. Observed: the residual-exfiltration notice naming `auth.openai.com`, `chatgpt.com` and `api.openai.com` with the required acknowledgement; the review of choices with protected profile `openai-account` and reused image IDs (runtime `a7633287…`, toolchain `0b69ba43…`, proxy `13adbfaf…`); the PATH note; the maintenance warning and authorization; guard packaging; `Sandbox qualification: locally-qualified`; `Sandbox: ready`; `Next authentication action: <command> login --device-auth`; `Authentication: pending` |
| Real systemd user-service activation, real login | Unavailable (not exercised) |

### Final verification (task 5.3)

| Check | Result |
| --- | --- |
| `bash -n`, ShellCheck | Passed; only the informational SC2015, SC2054 and SC2329 classes, as before |
| `--wrapper` | Passed: 67 tests |
| `--shared` (includes `test_alignment.py`, `test_reference_copy.py`) | Passed: 142 tests, 27 skipped (run by the modes) |
| `--setup` | Passed: 63 tests |
| `--setup-runtime` | Passed: 2 tests |
| `--qualification` | Passed: 18 tests |
| Default runtime mode | Passed: 14 tests |
| `--network` | Passed: 21 tests. The first full run had 1 failure: `test_guarded_arguments_stdin_status_and_tty_both_state_modes` expected the application argv without the new protected `sandbox_mode` override; the per-agent expectation was updated. The synthetic Responses API test now runs `codex exec` through the wrapper without `--sandbox`; the banner reports `sandbox: danger-full-access` and the tool writes its sentinel |
| `openspec validate add-container-setup --strict`, `git diff --check` | Passed |
| Parity row | Identical Codex row in this repository and in `claude-container/docs/network-contract.md` (uncommitted there until the archive step) |

## Adoption of `sandbox-ref-3`: 2026-11-10

The OpenCode port found that the shared guard test ran the agent with no
writable home. `claude-container` fixed `tests/test_guard.py` and tagged
`sandbox-ref-3` (commit `449ce60f956f0b51ff0e8818819c1377f7902a4d`). The test
is the only shared file that differs from `sandbox-ref-2`. It was copied here,
and the manifest, tag and commit in `tests/test_reference_copy.py` were
updated.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_reference_copy`, with the sibling checkout at the tag | Passed: 5 tests |
| `bash tests/run-runtime.sh --shared` | Passed: 142 tests, 27 skipped |
| `bash tests/run-runtime.sh --guard` | Passed: 19 tests, 1 skipped |

## Adoption of `sandbox-ref-4`: 2026-11-10

`claude-container` tag `sandbox-ref-4` (commit
`49a871b6bee21926112c547bc3a97562c933e6bd`) differs from `sandbox-ref-3` only
in `tests/test_setup.py`, which now supports API-key-only profiles (OpenCode).
The Codex profile's first method is the `account` login method, so its checks
are unchanged.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_reference_copy`, with the sibling checkout at the tag | Passed: 5 tests |
| `bash tests/run-runtime.sh --shared` | Passed: 142 tests, 27 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 63 tests |

## Adoption of `sandbox-ref-5`: 2026-11-10

`claude-container` tag `sandbox-ref-5` (commit
`3388b6ee45a1b9943f8f4aed77c0b1740a9ab4f8`) adds two parent-directory
creations to `tests/test_setup.py`, for nested configuration homes such as
OpenCode's `.config/opencode`. Codex's `.codex` is unaffected.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_reference_copy` | Passed: 5 tests |
| `bash tests/run-runtime.sh --shared` | Passed: 142 tests, 27 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 63 tests |

## Adoption of `sandbox-ref-6`: 2026-11-10

`claude-container` `sandbox-ref-6` (commit `3150bfe`) adds the optional profile
field `install.files`: setup installs the declared agent files, the
qualification identity binds them, and the shared qualification test
installation copies them with `Containerfile` and `.containerignore`. This
repository declares none, so its installation is unchanged. The changed shared
files are copied unchanged and `tests/test_reference_copy.py` moves to the
tag. The first Codex qualification run had one transient failure in `test_concurrent_gates_publish_complete_atomic_reports`; two reruns passed.

| Check | Result |
| --- | --- |
| `--shared` (includes `test_reference_copy.py`) | Passed: 143 tests, 27 skipped (run by the modes) |
| `--setup` | Passed: 63 tests |
| `--qualification` | Passed: 18 tests |

## Adoption of `sandbox-ref-7`: 2026-11-10

`claude-container` `sandbox-ref-7` (commit `d52a031`) adds the optional profile
field `install.runtime_build`. With `wrapper`, setup builds the runtime image
through the installed wrapper's build-only `--container-build`; the default
`recipe` keeps the direct `podman build`. This repository declares nothing, so
its setup is unchanged. The changed shared files are copied unchanged and
`tests/test_reference_copy.py` moves to the tag.

| Check | Result |
| --- | --- |
| `--shared` (includes `test_reference_copy.py`) | Passed: 144 tests, 27 skipped (run by the modes) |
| `--setup` | Passed: 64 tests |
| `--qualification` | Passed: 18 tests |

## Adoption of `sandbox-ref-8`: 2026-11-10

`claude-container` `sandbox-ref-8` (commit `12cffab`) changes only the shared
`tests/test_setup.py`: the runtime build test patches the dispatch point
`build_runtime`, so it also holds for profiles that build through the wrapper.

| Check | Result |
| --- | --- |
| `--shared` (includes `test_reference_copy.py`) | Passed: 144 tests, 27 skipped (run by the modes) |
| `--setup` | Passed: 64 tests |

## Adoption of `sandbox-ref-9`: 2026-11-10

`claude-container` tag `sandbox-ref-9` (commit `8b191e5`) lets an account method
declare empty `login_args`, so setup can offer sign-in inside the interactive
agent (needed by Antigravity, whose CLI has no login command). The changed
shared files `network/agent_profile.py`, `setup/setup.py`,
`tests/test_agent_profile.py` and `tests/test_setup.py` were copied unchanged;
the `tests/test_reference_copy.py` manifest moved to the tag. This profile is
unaffected: its methods keep their current setup behavior.

| Check | Result |
| --- | --- |
| `bash tests/run-runtime.sh --shared` | Passed: 145 tests, 27 skipped (run by the modes) |
| `bash tests/run-runtime.sh --setup` | Passed: 65 tests |

## OpenAI documentation MCP extension profiles (`add-openai-docs-profile`): 2026-11-10

An operator test in provider mode showed the OpenAI documentation MCP server
(`codex mcp add openaiDeveloperDocs --url https://developers.openai.com/mcp`)
failing with `error sending request for url
(https://developers.openai.com/mcp?source=codex)`: the host is in no profile,
so the proxy denied it. The operator chose to allow it explicitly. Base
profiles are exact in the shared policy code, so the host is in two new
extension profiles, `openai-api-docs` and `openai-account-docs`, under policy
revision `openai-2026-11-10-v1`.

The same test showed `Running without the shared background server:
command-line configuration overrides (-c, --enable, --disable, or --search)
requires embedded mode.` This is expected: the protected `-c` overrides select
embedded mode, and the shared background server needs a Unix listener that the
guard denies. It is now documented in the README.

### Measurement (Codex 0.167.0, logging CONNECT proxy, dummy key)

| Check | Result |
| --- | --- |
| MCP client and `HTTPS_PROXY` | Honored: every MCP connection used the proxy |
| CONNECT authorities for the MCP server | Only `developers.openai.com:443` (5 tunnels for `codex mcp list` plus `codex exec`; 2 for `codex mcp list` alone) |
| Other hosts seen, denied, not needed by the MCP | `api.openai.com` (model, dummy key), `chatgpt.com`, `github.com`, `api.github.com` |
| Real check through the production proxy (`SANDBOX_EXTERNAL_TESTS=1`, no credentials) | `openai-account-docs`: `codex mcp list` reached the server (auth status `Unsupported`, no denial). `openai-account`: auth status `Unknown` and a sanitized `policy-denied` entry for `developers.openai.com` |

### Verification

| Check | Result |
| --- | --- |
| Policy against the profile rules, `--network-policy`, `test_agent_profile` | Passed (14 policy tests) |
| `--wrapper` | Passed: 68 tests, including key forwarding for every `api` profile and the help text |
| `--shared` | Passed: 145 tests, 27 skipped |
| `--network` targeted: controlled `-docs` profiles bind and deny correctly | Passed: 2 tests (documentation host allowed only under `-docs`; `mcp.example.com` and `ab.chatgpt.com` still denied) |
| ShellCheck | 11 findings, all present before this change; none new |
| `--network` (full) | Passed: 23 tests, 1 skipped (the opt-in real MCP check, run separately above) |
| markdownlint | Only MD013 on table rows, as in the existing tables |
| `openspec validate add-openai-docs-profile --strict`, `git diff --check` | Valid, clean |

## Quiet restricted defaults (`quiet-codex-defaults`): 2026-11-11

The operator asked for a quiet, useful default restricted session. Restricted
launches now pass a protected `--no-daemon` before the protected `-c`
overrides, and `openai-account` includes `developers.openai.com:443` for the
OpenAI documentation MCP. `openai-account-docs` is removed; `openai-api` and
`openai-api-docs` are unchanged. Policy revision `openai-2026-11-11-v1`;
existing provider installations requalify once.

### Measurement (Codex 0.167.0, PTY, `--network=none`, dummy key)

| Check | Result |
| --- | --- |
| TUI with the protected `-c` overrides, without `--no-daemon` | F2 panel: `Warnings · 1 of 1 · Startup: Running without the shared background server…` |
| Same, with `--no-daemon` | F2 panel: `No warnings` |
| `--no-daemon` before `exec`, `login --help`, `mcp list` | Accepted (exit 0) |
| Offline TUI through the qualified wrapper (disposable state, synthetic `auth.json`) | Codex started; F2 panel `No warnings`; no notice in the output |
| `codex mcp list` through the wrapper (offline) | Exit 0, no notice |

### Verification

| Check | Result |
| --- | --- |
| `--wrapper` | Passed: 68 tests (`--no-daemon` first protected argument, absent in shell and `unrestricted`; key forwarding per policy `authentication`) |
| `--shared` | Passed: 145 tests, 27 skipped |
| `--network-policy` | Passed: 14 tests |
| `--network` with `SANDBOX_EXTERNAL_TESTS=1` | Passed: 23 tests. Real check: `openai-account` reached the documentation MCP (auth status `Unsupported`, no denial); `openai-api` denied `developers.openai.com` (`policy-denied`) |
| `bash -n`, ShellCheck | Clean syntax; same findings as before the change, none new |
| markdownlint, `git diff --check` | Only MD013 on table rows, as in the existing tables; clean |
| `openspec validate quiet-codex-defaults --strict` | Valid |

A repeated `--network` run under load once failed the lifetime test
(`test_agent_budgets_are_effective_and_lifetime_cleans_owned_proxy`, exit 255
without the lifetime notice); it passed in the full runs before and after.

## Adoption of `sandbox-ref-10`: 2026-11-11

Copied from `claude-container` tag `sandbox-ref-10` (commit `0f6585f`):

- `network/agent_profile.py`, `setup/common.py`, `setup/setup.py`;
- `tests/test_agent_profile.py`, `tests/test_setup.py`.

The `tests/test_reference_copy.py` manifest moved to the tag. Codex has no
shared directories, so the profile keeps the default
`native.private_shared_dirs: false`. A failed setup smoke launch now shows the
wrapper's sanitized stderr.

| Check | Result |
| --- | --- |
| `bash tests/run-runtime.sh --shared` | Passed: 146 tests, 27 skipped (run by the modes) |
| `bash tests/run-runtime.sh --setup` | Passed: 68 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests |
| `bash tests/run-runtime.sh --wrapper` | 68 tests; 66 passed. `test_permanently_stalled_creation_signal_matrix` failed in 2 subtests on `elapsed > 3` (2.6 to 2.9 s), also when run alone and on `main` without this adoption. The wrapper and `test_wrapper.py` are unchanged; this is recorded as an environment timing issue after the host crash, not a regression |

A first run of all wrappers' suites was interrupted by a host crash. Its
leftover test containers were removed before this run.

## Operator authenticated session: 2026-11-11

The operator ran an authenticated Codex session in provider mode with the
setup-default profile `openai-account`. In the TUI, they asked the model to confirm
that it could use the harness tools and to report the sandbox's access limits.
The model did both, and the operator found the result correct.

Earlier the same day, after the documentation-MCP change, the operator had already confirmed that Codex works with authentication. That confirmation was not recorded at the time, and this section records it.

This covers an authenticated model request with tool use through the sandbox.
Token refresh and the `openai-api` key checks remain pending. Full profile verification under the readiness checklist is not
claimed. The checklist also covers streaming and long-lived requests,
WebSockets, sign-in, token reuse and refresh, CA behavior and shell mode.

## Adoption of `sandbox-ref-11` and lab-host fixes (`adopt-lab-host-fixes`): 2026-11-11

Copied from `claude-container` tag `sandbox-ref-11` (commit `d17e865`):

- `network/.containerignore`, `network/README.md`, `network/agent_budgets.py`;
- `network/control.py`, `network/guard-build.Containerfile`, `network/guard.c`;
- `network/proxy.py`, `network/proxy_hardening.py`;
- `network/qualification_peer.py`, `network/qualification_probe.py`,
  `network/qualification_records.py`, `network/qualification_runtime.py`;
- `network/qualify.py`, `network/session.py`;
- `setup/setup.py`, `setup/smoke.py`;
- `tests/test_guard.py`, `tests/test_network_policy.py`,
  `tests/test_qualification.py`, `tests/test_session.py`, `tests/test_setup.py`.

The `tests/test_reference_copy.py` manifest moved to the tag.

The same change ports the reference's lab-host launcher and recipe
adaptations to Codex:

- the `unix://` host socket path from Podman 5 is reduced to its path;
- each budget is requested only when the engine reports its cgroup
  controller. An unenforced budget gets a notice, and the created
  configuration must carry every enforced budget and no unenforced one;
- `/run/secrets` is masked with an empty read-only tmpfs;
- `--read-only-tmpfs=false` is replaced by a `noexec` 64 MiB `/dev`,
  `devpts` and an empty read-only `/dev/shm`. Codex `/tmp`, `/var/tmp` and
  `/run` are unchanged;
- the opted-in host CA is passed to both build paths as the `build-ca`
  secret, and `.containerignore` admits `podman-build-secret*`;
- Debian packages are fetched over verified HTTPS, bootstrapped from the
  base image's Node.js roots.

The wrapper test fixture now copies `network/agent_budgets.py` and answers the
controller query. Without that fixture, 21 wrapper tests fail on the shared
files alone.

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 348 tests, 68 skipped. `test_permanently_stalled_creation_signal_matrix` failed once on timing (`stall-owned`, SIGHUP) and passed twice when rerun; this is the known timing-sensitive test |
| `python3 -m unittest discover -s tests -p test_wrapper.py` | Passed: 74 tests, 1 skipped. New cases: Podman 5 socket URL and invalid `unix://` values; every subset of delegated controllers, with arguments, notices and inspection; unverifiable controller lists rejected before state creation; unenforced budget present or enforced budget missing; device and secrets mounts in every unrestricted mode, offline and provider; proxy secrets mask and budgets; build secret with and without trust, for `--container-build` and for a missing image |
| `python3 -m unittest tests.test_image_pins` | Passed: 6 tests. New checks: HTTPS-only Debian sources, no disabled verification, an optional `build-ca` secret, bootstrap removal, and the toolchain recipe |
| `bash tests/run-runtime.sh --shared` | Passed: 158 tests, 28 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 71 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests |
| `bash tests/run-runtime.sh --qualification` | Passed: 26 tests. Uses `localhost/codex-guard-toolchain:development` (`215f5ffc1023`), built from the copied recipe |
| `bash tests/run-runtime.sh --guard` | Passed: 20 tests, 1 skipped (the 305-second idle check, `--guard-idle`) |
| `bash tests/run-runtime.sh --network` | Passed: 23 tests, 1 skipped (`developers.openai.com`, external) |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 14 tests. Includes the tmpfs capacities and execution, and Bubblewrap and `codex sandbox` without capabilities under the new `/dev` |
| Runtime image `localhost/codex-cli:adopt-ref-11` | Built with the wrapper's build arguments (`podman build --tag ... --file Containerfile .`), because this session has no host-visible private state for a wrapper run. Image `8ae054805108`. Debian sources `https://`, no `/tmp/apt-bootstrap-ca.pem`, `ca-certificates` installed, `codex-cli 0.167.0`, OpenSpec `1.16.0` |
| `bash -n codex-container.sh`, `git diff --check`, `openspec validate adopt-lab-host-fixes --strict` | Passed, clean, valid |
| Parity table | SHA-256 `893682205ada6457060a60b3a7cacc48ec8fbc8c78db8422a38344846047cf86`, identical to claude-container |
| Operator `--container-setup` (refresh approved) and a session on this host, the Rocky Linux 9 lab host and the newer WSL host | Pending: the operator runs them after the push |

Every restricted installation must rebuild and rerun setup or qualification.
The qualification identity, the shared code digests and the runtime image
identity all change.

### Image working directory fix (`adopt-lab-host-fixes`, tasks 7.x): 2026-11-12

The operator's `--container-setup` on the Rocky Linux 9 lab host, on the
adoption above, failed in the qualification gate with
`chowning container ... workdir to container root: potentially insufficient
UIDs or GIDs available in user namespace (requested 31600276:31600276 for
.../merged/workspace)`. The cause is in the recipe:

- `WORKDIR /workspace` was the recipe's last step before `ENTRYPOINT`, so the
  directory was in no image layer;
- the shared gate containers pass no `--workdir`, so Podman created the
  directory at every start and chowned it;
- under `--userns=keep-id`, that chown fails for the operator's domain UID.

The fix creates `/workspace` in the package step
(`mkdir -p /codex-home /workspace`). `tests/test_image_pins.py` now rejects a
`WORKDIR` that no earlier `RUN` step creates.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_image_pins` | Passed: 7 tests, including the new workdir check and its mutated recipe |
| Runtime image `localhost/codex-cli:adopt-ref-11` rebuilt | Image `1ba1ef985c20`. `podman export` of a fresh container lists `workspace/` (root, 755, build time 07:10). A `--userns=keep-id` container without `--workdir`, started at 07:12, shows the unchanged build time, so the engine did not create the directory |
| `bash tests/run-runtime.sh --qualification` with that image | Passed: 26 tests |
| `bash tests/run-runtime.sh` (`test_runtime.py`) with that image | Passed: 14 tests |
| Operator `--container-setup` on the Rocky Linux 9 lab host | Passed (operator-reported, 2026-11-12): setup completed on the image with the fix, and the operator's own tests on that host passed |

Follow-up, not in this change: the shared gate containers in
`network/qualify.py` should pass `--workdir /`, so they never depend on an
image workdir. This needs a claude-container change and tag `sandbox-ref-12`.

## Adoption of `sandbox-ref-12`: 2026-11-12

Copied from `claude-container` tag `sandbox-ref-12` (commit `fd196c9`): `network/qualification_records.py`, `network/qualify.py`, `tests/test_qualification.py`, `tests/test_setup.py`.
The `tests/test_reference_copy.py` manifest moved to the tag.

The gate containers and the security-identity probe now pass `--workdir /`.
The shared runtime-build test pins `runtime_build: recipe`. Codex already
creates `/workspace` in its image, so no observed behavior changes. The
shared code digests change, so restricted installations rerun qualification.

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 350 tests, 68 skipped |
| `bash tests/run-runtime.sh --shared` | Passed: 159 tests, 28 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 71 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests |
| `bash tests/run-runtime.sh --qualification` | Passed: 27 tests |
| `bash tests/run-runtime.sh --guard` | Passed: 20 tests, 1 skipped (the 305-second idle check) |
| `bash tests/run-runtime.sh --network` | Passed: 23 tests, 1 skipped (`developers.openai.com`, external) |
| Runtime image used | `localhost/codex-cli:adopt-ref-11` (`1ba1ef985c20`), the current recipe |
| Operator `--container-setup` on the hosts in use | Pending |

## Engine-provided `/dev` for pseudo-terminals: 2026-11-12

Change `use-engine-dev-for-pseudo-terminals`, launcher only, as in the Claude
reference (claude-container `docs/validation.md`, same title). No shared file
changes.

Codex and shell containers no longer mount their own `/dev` tmpfs or
`devpts`. The explicit `devpts` from `sandbox-ref-11` took the kernel
defaults `mode=600,ptmxmode=000`, so no process in a session could open a
pseudo-terminal ("out of pty devices"). The terminal itself attached,
because the engine allocates the console outside that `devpts`. The engine's
`devpts` is `mode=620,ptmxmode=666`. On Podman 5, `/dev` is now the engine's
writable tmpfs without `noexec`. Codex's `/tmp` and `/var/tmp` were already
executable. The requirement "Terminal-compatible device mounts" is replaced
by "Engine-provided device mounts allow pseudo-terminals".

| Check | Result |
| --- | --- |
| Codex image `localhost/codex-cli:adopt-ref-11` (`1ba1ef985c20`) with the previous `/dev` arguments | `pty.openpty()`: "out of pty devices" |
| `test_pseudo_terminals_and_device_masks` (new) with the previous launcher | Failed: "out of pty devices" |
| `test_pseudo_terminals_and_device_masks` with the fix | Passed |
| `tests/test_wrapper.py` | Passed: 74 tests, 1 skipped. With the previous launcher, the updated assertions fail (15 failures) |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 351 tests, 69 skipped (the runtime tests are opt-in) |
| `bash tests/run-runtime.sh` (`test_runtime.py`, image `1ba1ef985c20`) | Passed: 15 tests, including `test_pseudo_terminals_and_device_masks`, `test_tmpfs_capacities_execution_and_exhaustion` and `test_tools_and_codex_sandbox_without_capabilities` |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host | Passed (operator-reported, 2026-11-12) on all three hosts |

Qualification digests the launcher, so restricted installations rerun
`--container-setup`. The runtime image is unchanged.

## Adoption of `sandbox-ref-14` and the toolchain library (`adopt-sandbox-ref-14`): 2026-11-13

Copied from `claude-container` tag `sandbox-ref-14` (commit `f06c885`):
`network/agent_profile.py`, `network/control.py`,
`network/qualification_records.py`, `setup/common.py`,
`tests/test_alignment.py`, `tests/test_qualification.py`,
`setup/toolchains.py`, `tests/test_toolchains.py`.
The `tests/test_reference_copy.py` manifest moved to the tag.

Wrapper port of the reference toolchain library (claude-container
`add-toolchain-library`, commit `e45957f`):
- `--container-toolchain add|list|remove|verify`, dispatched before the
  network mode;
- `CODEX_CONTAINER_TOOLCHAINS` and `CODEX_CONTAINER_TOOLCHAINS_DIR`;
- the read-only `/toolchains` mount (`ro,nosuid,nodev`), with
  `--mount-target /toolchains` in restricted modes;
- default toolchain `PATH` entries appended after the image `PATH`.

The README has a "Toolchains" section with the `AGENTS.md` instruction line;
the example recipes are linked in claude-container.

The first apply of this change adopted `sandbox-ref-13`. It was discarded
before any commit: with that tag the shared `QualificationRuntime` fixture did
not install `setup/`, and six `--qualification` tests failed. The reference
fixed it in `sandbox-ref-14`. The wrapper port was carried over unchanged as a
patch.

`tests/run-runtime.sh` now mounts a private executable tmpfs at
`/sandbox-test-tmp` as `SANDBOX_TEST_TMPDIR`, and `tests/test_wrapper.py`
creates its fixtures there. Before, `--wrapper` failed (291 failures) because
the image's world-writable `/tmp` is refused as an ancestor of the toolchain
library.

Fixture adaptations required by the new mount:
- `tests/test_wrapper.py`:
  - fixtures use a synthetic `HOME`;
  - the root and home-workspace cases set `CODEX_CONTAINER_TOOLCHAINS=0`, or
    expect the overlap stop;
  - the volume list includes the library;
  - the `readlink` resolver case omits the library.
- `tests/test_runtime.py`: `test_real_worktrees` exposes a parent without the
  synthetic home, and the nested caller passes `HOME`.

| Check | Result |
| --- | --- |
| New `tests/test_wrapper.py` cases with the previous launcher | Failed as intended (dispatch, mount, private creation, unsafe library, disabled mount, appended `PATH`, restricted `--mount-target`, home workspace overlap) |
| `python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_toolchains` (private tmpfs) | Passed |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 382 tests, 72 skipped |
| `bash tests/run-runtime.sh --shared` | Passed: 160 tests, 28 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 71 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests |
| `bash tests/run-runtime.sh --qualification` | Passed: 28 tests |
| `bash tests/run-runtime.sh --guard` | Passed: 20 tests, 1 skipped |
| `bash tests/run-runtime.sh --network` | Passed: 24 tests, 1 skipped, including a toolchain added on the host during an offline session, which became usable without direct network |
| `bash tests/run-runtime.sh --wrapper` | Passed: 80 tests (291 failures before the runner change) |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 17 tests, including archive and image sources, a failing check, the read-only mount, the image's `node` and `python3` kept first, and the omitted mount |
| Five-wrapper parity table | Identical to claude-container's (`sandbox-ref-14`) |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host, `java -version` with the Temurin 21 toolchain, and `--container-toolchain verify java21` | Passed (operator-reported, 2026-11-13); `main` pushed |

Runtime image: `localhost/codex-cli:setup-930356c8…` (the Containerfile is
unchanged). Qualification digests the launcher and `setup/toolchains.py`, so
restricted installations rerun `--container-setup`.

## Adoption of `sandbox-ref-16`: 2026-11-14

Copied from `claude-container` tag `sandbox-ref-16` (commit `1fa091e`):
`setup/toolchains.py`, `tests/test_toolchains.py`.
The `tests/test_reference_copy.py` manifest moved to the tag.

- `sandbox-ref-15` protects every `XDG_` variable from toolchains, both in
  `add` and in `launch-env`. Codex sets none, but the shared rule applies to
  every wrapper.
- `sandbox-ref-16` makes a comment agent-neutral.

The README "Protected variables" bullet now names `XDG_` variables. The
launcher and the wrapper tests are unchanged.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_toolchains` (private tmpfs) | Passed |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 383 tests, 72 skipped |
| `bash tests/run-runtime.sh --shared` | Passed: 160 tests, 28 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 71 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests |
| `bash tests/run-runtime.sh --qualification` | Passed: 28 tests |
| `bash tests/run-runtime.sh --wrapper` | Passed: 80 tests |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 17 tests |
| Five-wrapper parity table | Identical to claude-container's (`sandbox-ref-16`) |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host | Passed (operator-reported, 2026-11-14); `main` pushed |

Runtime image: `localhost/codex-cli:setup-930356c8…`. `setup/toolchains.py`
is qualified code, so restricted installations rerun `--container-setup`.

## Adoption of `sandbox-ref-17`: 2026-11-14

Copied from `claude-container` tag `sandbox-ref-17` (commit `a23f155`):
`setup/toolchains.py`, `tests/test_toolchains.py`.
The `tests/test_reference_copy.py` manifest moved to the tag.

`sandbox-ref-17` splits the protected toolchain variables into two groups:

- **Neutral:** the same in every wrapper, now including
  `DBUS_SESSION_BUS_ADDRESS`. `add` rejects them, and `launch-env` fails on
  them.
- **Profile:** Codex's own prefix, configuration, approval and credential
  variables. `add` rejects them. When another wrapper's toolchain in the
  shared index sets one, `launch-env` leaves it out of the session and prints
  one warning naming the toolchain.

The README "Protected variables" bullet describes both groups. The launcher
reads only the standard output of `launch-env`, and the warnings go to
standard error, so the launcher and the wrapper tests are unchanged.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_toolchains` (private tmpfs) | Passed: 38 tests, 1 skipped |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 385 tests, 72 skipped |
| `bash tests/run-runtime.sh --shared` | Passed: 160 tests, 28 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 71 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests |
| `bash tests/run-runtime.sh --qualification` | Passed: 28 tests |
| `bash tests/run-runtime.sh --wrapper` | Passed: 80 tests |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 17 tests. The first run in the sequence stopped without output during `test_concurrent_reservation_with_stopped_container` (exit 1, no failure reported); a rerun on its own passed |
| Five-wrapper parity table | Identical to claude-container's (`sandbox-ref-17`) |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host | Passed (operator-reported, 2026-11-14); `main` pushed |

Runtime image: `localhost/codex-cli:setup-930356c8…`. `setup/toolchains.py`
is qualified code, so restricted installations rerun `--container-setup`.

## Adoption of `sandbox-ref-18`: 2026-11-15

Copied from `claude-container` tag `sandbox-ref-18` (commit `958465b`):
`network/agent_profile.py`, `setup/common.py`, `setup/toolchains.py`,
`tests/test_agent_profile.py`, `tests/test_alignment.py`, `tests/test_setup.py`,
`tests/test_toolchains.py`.
The `tests/test_reference_copy.py` manifest moved to the tag.

`sandbox-ref-18` adds the optional profile field `native.protected_env`, runs
the toolchain check in `/`, refuses an isolated state directory that overlaps
the workspace on managed launches, and makes the alignment test check the
launcher's code and its help text separately. No Codex fixture needed
adapting.

Codex changes, from the cross-wrapper review of 2026-11-14:

- **Agent variables:** `agent/profile.json` declares `CODEX_` and `OPENAI_`.
  A default toolchain could previously set `OPENAI_BASE_URL` in Codex
  sessions; `launch-env` now leaves it out with a warning.
- **Name collisions (M2):** after a failed create without an ID, an existing
  container with the candidate name is a collision only when its session
  label differs. This session's own container is reported as the creation
  failure and removed in cleanup, instead of being left behind while the
  wrapper tried the next name.
- **Label recovery (M2):** when creation was interrupted or failed without a
  published ID, cleanup looks up the session label (`ps --all --no-trunc
  --filter label=…`), confirms exactly one ID by inspecting its label, and
  removes it. A failed lookup, several IDs or an unconfirmed label keep the
  "Creation outcome unresolved" report.
- **State inside the workspace (M3):** direct launches refuse a
  `CODEX_CONTAINER_STATE_DIR` that is, contains or lies inside the workspace
  (the parent in worktree mode), before any engine call. The usage text and
  the README document it.

The fake engine in `tests/test_wrapper.py` now answers the session-label
lookup and label inspection. The new tests (`test_toolchain_cannot_set_codex_variables`,
`test_owned_name_is_not_a_collision`, `test_interrupted_creation_is_recovered_by_label`,
`test_state_overlapping_the_workspace_fails_without_engine`) fail on `main`
and pass on the branch.

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 393 tests, 73 skipped |
| `bash tests/run-runtime.sh --shared` | Passed: 161 tests, 28 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 72 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests |
| `bash tests/run-runtime.sh --qualification` (not in the tool's checklist; shared `setup/` modules are qualified code) | Passed: 28 tests |
| `bash tests/run-runtime.sh --wrapper` | Passed: 84 tests |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 17 tests |
| Five-wrapper parity table | Identical to claude-container's (`sandbox-ref-18`) |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host | Passed (2026-11-15, reported by the operator after the push) |

Runtime image: setup image `04133a4bc2e7`
(`localhost/codex-cli:setup-930356c8…`), tagged `localhost/codex-cli:latest`
only for the runs and untagged by name afterwards. Shared qualified code
changes, so restricted installations rerun `--container-setup`.

## Adoption of `sandbox-ref-20`: 2026-11-16

`sandbox-container` is now the reference (it replaced `claude-container`).
Copied from `sandbox-container` tag `sandbox-ref-20` (commit `d4fd4ca`) with
`tools/propagate.py`: `network/README.md`, `network/agent_profile.py`,
`network/policy.py`, `network/qualification_records.py`, `network/qualify.py`,
`network/session.py`, `setup/common.py`, `setup/setup.py`, `setup/toolchains.py`,
`tests/sandbox_profile.py`, `tests/test_agent_profile.py`, `tests/test_alignment.py`,
`tests/test_guard.py`, `tests/test_qualification.py`, `tests/test_session.py`,
`tests/test_setup.py` and the fixture profiles in `tests/fixtures/`. The
`tests/test_reference_copy.py` manifest moved to the tag and names
`sandbox-container` as its sibling. Per-agent: `tests/test_setup_wrapper.py`
(copied from Claude), the lifetime notice measured with `EPOCHREALTIME` plus a
boundary test (failed with the old launcher), documents pointing at
`sandbox-container`, parity table fixed by hand.

Runtime image: `localhost/codex-cli:setup-12c915b01d424f1391f37bdda7c344a7`
(`04133a4bc2e7`); WSL2 6.6.87.2, Podman 4.9.3. The host crashed during the first
run; the suite was rerun from the start.

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 411 tests, 71 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 66 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests |
| `bash tests/run-runtime.sh --qualification` | Passed: 28 tests |
| `bash tests/run-runtime.sh --guard` | Passed: 20 tests, 1 skipped |
| `bash tests/run-runtime.sh --network` | 24 tests, 1 skipped: `test_agent_budgets_are_effective_and_lifetime_cleans_owned_proxy` failed once (lifetime notice missing after a real 4 s expiry, status 255); passed in 2 of 2 isolated reruns. Recorded as a timing flake of the real-expiry notice |
| `bash tests/run-runtime.sh --network-policy` | Passed: 15 tests |
| `bash tests/run-runtime.sh --network-feasibility` | Passed: 1 test |
| `bash tests/run-runtime.sh --wrapper` | Passed: 85 tests |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 17 tests |
| `git diff --check`, `bash -n codex-container.sh` | Passed |
| Operator `--container-setup` on the three hosts (`sandbox-ref-21`) | Passed (operator, 2026-11-16) |

## Lifetime notice clock (2026-11-16)

The real-expiry lifetime notice was intermittently missing: about one run in ten
of `test_session_lifetime_limit_and_early_exit` in `antigravity-container`, and
once in the Codex `--network` suite, with exit status 255 but no notice. Bash
`EPOCHREALTIME` follows the wall clock, and WSL2 steps it backwards to
resynchronise with the host: in 30 raw `podman create --timeout 3` plus
`podman start --attach` runs, the monotonic clock always measured at least
3.9 s, while the wall clock measured 2.15 s once (a 1.84 s backward step).

The launcher now measures the session from just before `podman create` with
`/proc/uptime` (monotonic, centiseconds since boot), falling back to `SECONDS`
only if `/proc/uptime` cannot be read. The threshold is unchanged: the notice
appears when a failing session has lasted at least the limit.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_wrapper -k lifetime -k boundary -k timeout` (disposable container), 5 runs | Passed 5 of 5 |
| `antigravity-container`: `bash tests/run-runtime.sh -k test_session_lifetime_limit_and_early_exit`, 10 runs | Passed 10 of 10 (before the fix: failed 2 of 10) |
| `bash -n` on the launcher | Passed |

No installed code, image or profile changes: installations need no new setup.

## Adoption of `sandbox-ref-21`: 2026-11-16

Copied from `sandbox-container` tag `sandbox-ref-21` (commit `4b25eae`) with
`tools/propagate.py`: `tests/sandbox_profile.py`, `tests/test_guard.py`. The
`tests/test_reference_copy.py` manifest moved to the tag; parity table fixed by
hand. The shared guard runtime test now mounts the image's own native home
(`AGENT_HOME`) instead of the fixture profile's home.

Runtime image: `localhost/codex-cli:setup-12c915b01d424f1391f37bdda7c344a7`; WSL2 6.6.87.2, Podman 4.9.3.

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 411 tests, 71 skipped |
| `bash tests/run-runtime.sh --guard` | Passed: 20 tests, 1 skipped |
| `git diff --check` | Passed |
| Operator `--container-setup` on the three hosts (`sandbox-ref-21`) | Passed (operator, 2026-11-16) |

Only shared test files changed: installations need no new setup for this tag.

## Adoption of `sandbox-ref-23` and `sandbox-ref-24`: 2026-11-17

Change `adopt-sandbox-ref-23`. Copied with `tools/propagate.py` from
`sandbox-container` tag `sandbox-ref-23` (commit `7d14706`): `launcher/core.sh`,
`tests/test_launcher.py`, `tests/fake_podman.py`,
`tests/fixtures/agent/launcher.sh`, `tests/fixtures/shell-agent/launcher.sh`,
`network/README.md`, `network/agent_profile.py`, `network/control.py`,
`network/qualification_records.py`, `network/qualify.py`, `setup/common.py`,
`setup/launch.py`, `setup/setup.py`, `tests/fixtures/agent/profile.json`,
`tests/sandbox_profile.py`, `tests/test_agent_profile.py`,
`tests/test_alignment.py`, `tests/test_network_policy.py`,
`tests/test_qualification.py`, `tests/test_setup.py`. Then from tag
`sandbox-ref-24` (commit `dd5d82e`): `launcher/core.sh`, `tests/test_launcher.py`.
The `tests/test_reference_copy.py` manifest moved to `sandbox-ref-24`, with
`launcher/` as a closed shared directory; the parity table was fixed by hand.

- **Launcher:** `codex-container.sh` is the reference's thin entry script;
  `agent/launcher.sh` holds Codex's profile values, `AGENT_CREDENTIALS`
  (`openai-api` and `openai-api-docs` with `OPENAI_API_KEY`, `openai-account`
  without) and three hooks: `agent_command_args` (protected
  `--no-daemon -c sandbox_mode="danger-full-access"` in restricted sessions and
  the ten provider-only `-c` overrides), `agent_approval_bypass` (`--yolo`) and
  `agent_help` (documents `CODEX_YOLO` and `OPENAI_API_KEY`).
- **Reference defect, fixed as `sandbox-ref-24`:** an inaccessible state
  directory stopped with a raw `cd: ...: Permission denied` (change
  `fix-inaccessible-state-diagnostic` in `sandbox-container`).
- **Temporary storage (design decision 3):** Codex declares no executable
  temporary storage. With the rebuilt image, shell sessions with shared,
  isolated and read-only state ran `codex --version`, `codex exec --help`,
  `codex login status` (not logged in) and a failing `codex exec`; Codex wrote
  no executable under `/tmp`, `/var/tmp`, `/run` or the home outside `.codex`
  (only Node's compile cache in `/tmp`, data files, and the image's own
  `/codex-home/.npm` copied into the tmpfs). With read-only state Codex warns
  that it cannot create its PATH aliases in `.codex` and proceeds; that is a
  read-only state limit, not `noexec`. The real network suite's actual Codex
  shell tool (synthetic Responses API) passed with `noexec` temporary storage.
- **`/run` (user, 2026-11-17: visible change):** the old launcher mounted `/run`
  with mode 1777; the core, like the reference and Claude (contract L7), does
  not, so the session user cannot write there. Two runtime cases that wrote to
  `/run` now assert that it is not writable.

Old tests gate (design decision 4): the `sandbox-ref-21` `tests/test_wrapper.py`
(85 cases) ran against the new entry script and core, with only its harness
adapted (the fake engine answers the `build-inputs-hash` label and the core's
one-line socket query; synthetic installations copy the core, the agent part
and the build inputs; the controlled `readlink` resolver answers only socket
paths; the isolated-home privacy case expects the core's wording). Against
`sandbox-ref-23`: 54 passed, 31 failed, with one lost behavior. Against
`sandbox-ref-24`: 57 passed, 28 failed, the same failing subtests minus
`test_inaccessible_state`; no lost behavior remains.

| Old case | Outcome | Maps to |
| --- | --- | --- |
| `test_api_key_follows_the_policy_authentication_method` | visible change | U10 (source inspection of the old launcher; rewritten in tests/test_wrapper.py) |
| `test_unreapable_client_reports_without_waiting` | visible change | source inspection of the old helper; the core reports "local client ... did not terminate within the deadline" (U9) |
| `test_verification_normal_terminators_and_socket_spaces` (build=True only) | visible change | U3/U16 build-only: no session after `--container-build` |
| `test_all_names_decimal_bounds_and_listing_error` | visible change | wording ("cannot list Podman containers") |
| `test_application_status_and_cleanup_failure` | visible change | wording; status preserved (U9 cleanup report "cleanup rm failed or timed out") |
| `test_budget_mismatch_and_inspection_failure_stop_before_start` | visible change | equivalent removal arguments (`rm --force --time 0 --ignore <id>`); start still refused |
| `test_creation_and_collision_query_failures` (exists=125) | visible change | phase 6: collisions confirmed by ownership label, not `container exists`; create diagnostics kept |
| `test_device_and_secret_mounts_in_every_unrestricted_mode` | visible change | U7 noexec tmpfs |
| `test_existing_state_relative_symlink_and_spaces` (relative path) | visible change | M14: CODEX_HOME must be absolute |
| `test_explicit_build_and_image_override` | visible change | U8/U12 build arguments (`--pull=never --format docker --label build-inputs-hash`) |
| `test_help_documents_hardening` | visible change | help text from the core (line break inside "drops all capabilities") |
| `test_help_documents_modes_migration_and_provider_limits` | visible change | U1: no migration text |
| `test_setup_entry_point_is_dedicated_and_help_takes_precedence` | visible change | U1 help text |
| `test_image_and_build_status_matrix` | visible change | U3 build-only inspects the image; a failed image inspection exits 1 with a diagnostic instead of the engine status (user, 2026-11-17: visible change) |
| `test_maintenance_gates_every_build` | visible change | same as above |
| `test_inaccessible_state` (mode=0) | lost behavior, fixed in `sandbox-ref-24` | against `sandbox-ref-23` the core stopped with a raw `cd: ...: Permission denied`; fixed in the reference by `fix-inaccessible-state-diagnostic` (`sandbox-ref-24`, shared case `test_inaccessible_state_and_ignored_permissions`); passes on `sandbox-ref-24` |
| `test_interrupted_creation_invalid_identity_and_control_failures` | visible change | wording of the core's cleanup reports (validated CID record, U9) |
| `test_interrupted_creation_is_recovered_by_label` | visible change | wording of the core's cleanup reports |
| `test_invalid_state_before_image_operations` | visible change | U16 build-only does not create or check state |
| `test_missing_mode_stops_before_engine_state_and_other_checks` | visible change | U1 provider default (to verify at adoption: verified) |
| `test_mode_and_delegation_rejections_precede_engine` | visible change | phase 1-2 union: setup guidance before mode-specific settings |
| `test_non_enforcing_modes_controlled_fixture` | visible change | wording ("use native Linux storage if permissions are not enforced") |
| `test_offline_order_arguments_and_status` | visible change | U8 label inspection adds one image query; qualification check after the name listing, before create |
| `test_permanently_stalled_creation_signal_matrix` | visible change | U9 immediate shutdown |
| `test_permissions_independent_and_exact_opt_in` | visible change | phase 5 union: `--unsetenv CONTAINER_CONNECTION` always; U14 shell receives its arguments |
| `test_provider_order_protected_overrides_and_api_key` | visible change | U7 noexec tmpfs; protected overrides and key otherwise as before |
| `test_socket_fallbacks_and_symlink` (default path) | visible change | fixture limit: the core checks the default socket before resolving it; the message names /run/user/<uid>/podman/podman.sock, the expected fallback |
| `test_stubborn_application_and_stalled_cleanup_are_bounded` | visible change | U9 rewrite; wording |
| `test_tmpfs_capacities_and_options` | visible change | U7/L7 noexec, /run noexec |

The other "to verify at adoption" cases passed against the core. The hook
cases (`test_yolo_case_insensitive_and_delegation_independent`,
`test_permissions_independent_and_exact_opt_in`,
`test_unrestricted_codex_keeps_its_own_sandbox`) and the Codex-only protected
arguments and API key are rewritten in the reduced `tests/test_wrapper.py`.

Environment: WSL2 6.6.87.2, Podman server 4.9.3 (client 4.3.1); image rebuilt
through the build-only path: `localhost/codex-cli:latest` `f96d5e50eef8`,
`build-inputs-hash`
`b57f58660850a52dce9c832e0dcaa2cc2d7b92b4a3f768a861a499a9eeb0d3af`.

| Check | Result |
| --- | --- |
| `--container-build` alone (real engine, maintenance) | Passed: built, labeled, no session container |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 450 tests, 72 skipped |
| `python3 -m unittest tests.test_reference_copy tests.test_alignment` (host Python, siblings present) | Passed: 22 tests |
| Mutated `agent/launcher.sh` (no bypass flag, no `--no-daemon`, one provider override and the `openai-api-docs` credential removed), `tests.test_wrapper` | Failed as expected: 22 failures; restored |
| `bash tests/run-runtime.sh --wrapper` | Passed: 118 tests (`test_launcher.py`, `test_wrapper.py`) |
| `bash tests/run-runtime.sh --shared` | Passed: 287 tests, 29 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 67 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests |
| `bash tests/run-runtime.sh --qualification` | Passed: 29 tests |
| `bash tests/run-runtime.sh --network` | Passed: 24 tests, 1 skipped |
| `bash tests/run-runtime.sh --guard` | Passed: 20 tests, 1 skipped |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | First run failed: 2 tests wrote to `/run`; after the `/run` update passed: 17 tests |
| `git diff --check`, `bash -n` on the entry script, core and agent part | Passed |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host | Passed (operator, 2026-11-17) |

The installed and qualified code changes (entry script, core, agent part):
installations rerun `--container-setup`.

## Adoption of `sandbox-ref-25`: 2026-11-18

Change `adopt-sandbox-ref-25`. Copied from `sandbox-container` tag `sandbox-ref-25`
(commit `6bed770`): `launcher/core.sh`, `setup/setup.py`, `tests/test_launcher.py`,
`tests/test_setup.py`. The `tests/test_reference_copy.py` manifest moved to the
tag; the parity rows were checked by hand.

With delegation enabled, the launcher and guided setup now refuse a reported host
socket path made only of slashes, and one that exists in the wrapper's namespace
as a non-socket (change `verify-delegated-socket-path` in `sandbox-container`). A
path the wrapper cannot see is still accepted as the remapped socket of a
containerized wrapper. No Codex file changed; the Codex tests ran unchanged. The
`network-egress` scenario for `--container-qualify` without a mode now states the
provider default.

Environment: WSL2 6.6.87.2, Podman server 4.9.3; image `localhost/codex-cli:latest`
`23c66b6f1bf8`, rebuilt through the build-only path (`build-inputs-hash`
`b57f58660850a52dce9c832e0dcaa2cc2d7b92b4a3f768a861a499a9eeb0d3af`, unchanged).

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_reference_copy tests.test_alignment` (host Python, siblings present) | Passed: 22 tests, no skips |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 451 tests, 72 skipped |
| `bash tests/run-runtime.sh --wrapper` | Passed: 119 tests |
| `bash tests/run-runtime.sh --setup` | Passed: 67 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 17 tests |
| `git diff --check` | Passed |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host | Passed (operator, 2026-11-18) |

The installed launcher core and setup change: installations rerun `--container-setup`.

## Codex 0.169.0 and OpenSpec 2.0.0 image pins (2026-11-18)

The change `pin-codex-0-169-0` uses the newest stable npm releases at least
72 hours old at the 2026-11-18 freeze. Codex 0.169.0 was published on November 13
and OpenSpec 2.0.0 on November 11. Codex 0.169.1 and 0.170.0 were still within
the 72-hour window. The base remains
`node:22-bookworm-slim@sha256:4b150b48b4116e2a22f2c39cc27025fbf4f153e2078fd3b14d159fdb5c7279da`.

| Image | Image ID | Reported Codex | Reported OpenSpec |
| --- | --- | --- | --- |
| Baseline | `23c66b6f1bf838d378db421693480058ab6b987dddcb78d0a444c0ac0ccfb732` | 0.167.0 | 1.16.0 |
| Updated | `7c185bec05cea191b92dca0a374c49c69b3d2abdd70a15b28294f27074dca11b` | 0.169.0 | 2.0.0 |

The maintenance build fetched Debian packages over HTTPS. Its build-inputs
hash is `cb457cf0ca22ae4419f38e5ab91ec4229d0deede6e390d4d886f85d3267d25eb`.
The updated image reports Node.js 22.23.4 and Python 3.11.2. Validation used
WSL2 6.6.87.2 x86_64, Podman client 4.3.1, rootless server 4.9.3 and Netavark.

### Endpoint inventory and native controls

The offline scan compared literal HTTPS URLs in the installed Linux x64
`codex`, `codex-code-mode-host` and `codex-voice-host` binaries. It also found
the same API-key names, CA environment variables, OAuth exchange and revocation
paths, device-code paths, and Responses API and ChatGPT route fragments.

| Host | Comparison with 0.167.0 |
| --- | --- |
| `api.openai.com` | Retained the Responses API route. The synthetic provider test exercised it with a dummy key. |
| `auth.openai.com` | Retained the OAuth and device-code routes. Both versions attempted only this host for `login --device-auth` through a reject-all loopback proxy with external networking disabled. |
| `chatgpt.com` | Retained `/backend-api/codex` for account requests. |
| `developers.openai.com` | Retained documentation URLs. The user-configured MCP server used this host through the production proxy. |
| `auth.api.openai.org`, `api.openai.org` | Additional staging references for identity and the decisions service in the tagged sources. |
| `codex-cloud-backend.chatgpt.com`, `codex-portals.api.openai.com` | Additional references for Cloud and the TCP tunnel feature in the tagged sources. |
| Other references | Both binaries reference `ab.chatgpt.com` and `persistent.oaistatic.com`. New literals include `registry.npmjs.org` and `rootnet.in`. |

The required hosts for `openai-api`, `openai-account` and `openai-api-docs`
match the previous inventory. The policy revision is `openai-2026-11-11-v1`.
The staging and feature classifications come from the
[tagged upstream sources](https://github.com/openai/codex/tree/rust-v0.169.0).

Codex accepted `--no-daemon`, `-c sandbox_mode="danger-full-access"`, and
`--yolo`. `exec --strict-config` rejected an unknown key. In both state modes
under the production guard, the Bubblewrap path failed to create the Netlink
route socket (exit 1). The legacy Landlock path required Bubblewrap (exit 101).
Both paths stopped before starting their commands.

### Documentation MCP and workspace trust

In a locally qualified session with the shipped `openai-api-docs` profile,
`codex mcp add openaiDeveloperDocs --url https://developers.openai.com/mcp`
wrote user-level configuration under a disposable `CODEX_HOME`. The real
server reported `enabled` and auth status `Unsupported` in `codex mcp list`,
matching the 0.167.0 measurement on the same profile.

The controlled provider fixture used the same destination set with local TLS
endpoints for the documentation MCP and Responses API. The workspace was
explicitly untrusted and had a project-level MCP entry for `mcp.example.com`.
The user-level server appeared in `mcp list`. `codex exec --strict-config`
initialized it and requested `tools/list` without `--trust`, then completed a
synthetic shell-tool exchange under the guard. The project entry generated no
CONNECT attempt. A separate explicit probe of `mcp.example.com:443` was denied.

| Invocation | Logged CONNECT attempts |
| --- | --- |
| `codex mcp list` | `developers.openai.com:443` (2) |
| `codex exec` | `api.openai.com:443` (9), `developers.openai.com:443` (1) |

The runs used a dummy API key and disposable configuration. The synthetic
Responses exchange stayed within the fixture.

### Offline OpenSpec round trip

OpenSpec 1.16.0 populated `.config/openspec/config.json` in disposable isolated
state. OpenSpec 2.0.0 read the same profile in the qualified offline shell with
guard `abi3-seccomp-mux-v1`. The temporary project passed `init --tools none`,
`new change`, `validate --all --strict --json`, and `list --json`. The
temporary change used `skip_specs: true`. The configuration files and their
checksums matched before and after.

### Acceptance checks

Both recipes passed the seven pin tests. Credential-free unit discovery ran
451 cases with the same 72 skips and matching case-by-case results on both
images. The reference-copy test verified byte identity with `sandbox-ref-25`
using the sibling checkout.

| Check | Result |
| --- | --- |
| `bash tests/run-runtime.sh --wrapper` | Passed all 119 tests. |
| `bash tests/run-runtime.sh --shared` | Ran 288 cases with 29 skips. The separate unit discovery covered the reference checkout comparison. |
| `bash tests/run-runtime.sh --setup` | Passed all 67 tests. |
| `bash tests/run-runtime.sh --setup-runtime` | Passed both tests. |
| `bash tests/run-runtime.sh` | Passed all 17 default runtime tests. |
| `bash tests/run-runtime.sh --qualification` | Passed all 29 tests. |
| `SANDBOX_EXTERNAL_TESTS=1 bash tests/run-runtime.sh --network` | 23 passed in the full run. The remaining live MCP test passed on an isolated rerun. |
| `bash tests/run-runtime.sh --guard` | Ran 20 cases with the opt-in idle check skipped. All other cases passed. |
| `bash tests/run-runtime.sh --guard-idle` | Passed. The guarded provider channel resumed after 305 seconds of inactivity. |
| `bash tests/run-runtime.sh --network-feasibility` | Passed the topology harness, including its expected unguarded Unix socket control. |
| `bash tests/run-runtime.sh --network-policy` | Passed all 15 tests. |
| `bash tests/run-runtime.sh --mux` | Passed all 26 tests. |

The full network run recorded one `tls-malformed` diagnostic for
`developers.openai.com`, which triggered the live MCP assertion under
`openai-account`. The rerun passed with auth status `Unsupported` in
`openai-account` and `policy-denied` in `openai-api`. Three additional
`mcp list` probes on each version returned `Unsupported` under the account
profile with clean host diagnostics. An unauthenticated MCP `initialize`
request returned a server identity and protocol version through the production
proxy on both images.

The guard suites used the prepared toolchain image
`a33a4e7a708555af127d04f788dc341decf4402077064deb64bb345720365654`.

`bash ../sandbox-container/tools/shellcheck.sh .` produced identical output
before and after. Its 98 existing findings comprise one SC2148, one SC2154 and
25 SC2034 findings in the agent launcher, plus 71 in the shared core and
fixtures. `git diff --check` and strict change validation passed. The local
OpenSpec 1.16.0 and the image's OpenSpec 2.0.0 both validated the change.

## Adoption of `sandbox-ref-28`: 2026-11-22

Change `adopt-sandbox-ref-28`, from `sandbox-ref-25` directly. It takes in
`sandbox-ref-26`, `sandbox-ref-27` and `sandbox-ref-28`:
- the process rlimit fallback and systemd-only cgroup delegation;
- the shared launcher files passing ShellCheck;
- Windows support on a Podman machine;
- the Windows setup guidance for agent wrappers.

Copied from `sandbox-container` tag `sandbox-ref-28` (commit `ba1ef14`):
- updated: `launcher/core.sh`, `network/README.md`, `network/agent_budgets.py`,
  `network/control.py`, `network/guard.c`, `network/proxy_hardening.py`,
  `network/qualification_probe.py`, `network/qualification_records.py`,
  `network/session.py`, `setup/common.py`, `setup/launch.py`, `setup/setup.py`,
  `setup/smoke.py`, `tests/fake_podman.py`, both fixture `launcher.sh`,
  `tests/test_alignment.py`, `tests/test_guard.py`, `tests/test_launcher.py`,
  `tests/test_qualification.py`, `tests/test_session.py` and
  `tests/test_setup.py`;
- added: the five `launcher/windows/` files, `tests/test_windows_bootstrap.py`,
  `tests/test_windows_enter.py` and `tests/windows/shim_tests.ps1`.

The `tests/test_reference_copy.py` manifest moved to the tag. The tool also
rewrote the Antigravity, OpenCode and Pi parity rows, which stay on
`sandbox-ref-25`; they were restored by hand.

By hand, as `docs/propagation.md` says:
- `codex-container.ps1` is a byte-for-byte copy of `sandbox-container.ps1`;
- `.gitattributes` was copied. The LF rewrite changed nothing: every tracked
  file was already LF in the index and the working tree;
- `agent/launcher.sh` gained the ShellCheck header of the reference agent part,
  which clears its 27 findings (25 `SC2034`, 1 `SC2148`, 1 `SC2154`).

Codex's own tests changed where the shared behavior did, as in Claude:
- `tests/test_setup_wrapper.py` is Claude's file, byte for byte: the two files
  were identical before. It adds a failing `systemctl`, the budget plan with the
  rlimit fallback and `cgroupfs`, and the case for setup without a launch
  service;
- `tests/test_runtime.py`: the budget checks follow the delegated controllers
  and the process mechanism, and the process probe uses a budget of 128 with
  200 children.

The README, `docs/setup.md` and `AGENTS.md` cover:
- the Windows entry for Codex, with the device-code login and
  `$env:OPENAI_API_KEY`;
- the installer;
- host CA trust on Windows;
- the Windows limits, including Bitdefender;
- the `cgroupfs` budgets, the rlimit fallback and the guard as init;
- the setup changes.

**This runner.** WSL2 `6.18.58.1-microsoft-standard-WSL2`, Podman server
4.9.3, the `systemd` cgroup manager and controllers `[cpu memory pids]`.
- The engine had no `localhost/codex-cli:latest`. Its
  `localhost/codex-cli:setup-be4219e7f2364ccbb675f772ba962c40` predates the
  Codex 0.169.0 pin, so the launcher refused it as stale (`build-inputs-hash`
  `b57f5866...`, inputs `cb457cf0...`). The adoption changes no build input.
- `localhost/codex-cli:latest` `8dbc6c66b85c` was rebuilt with
  `--container-build`, `build-inputs-hash` `cb457cf0...`. The runner's network
  intercepts TLS, so the build used host CA trust with the session's CA bundle
  as the build secret.
- For the guard toolchain,
  `localhost/codex-guard-toolchain:setup-be4219e7f2364ccbb675f772ba962c40`
  was also tagged `localhost/codex-guard-toolchain:development`, the name that
  `--guard`, `--qualification` and `--network` use.
- The unit discovery and `--wrapper` used the older image only as the test
  container.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_reference_copy tests.test_alignment` (host Python, siblings present) | Passed: 26 tests, no skips |
| `bash tools/shellcheck.sh ../codex-container`, `bash tools/powershell.sh ../codex-container` (from `sandbox-container`) | Passed: no finding, 62 shim cases |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 506 tests, 80 skipped |
| `bash tests/run-runtime.sh --wrapper` | Passed: 123 tests, 1 skipped |
| `bash tests/run-runtime.sh --shared` | Passed: 303 tests, 35 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 88 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests |
| `bash tests/run-runtime.sh --qualification` | Passed: 31 tests |
| `bash tests/run-runtime.sh --guard` | Passed: 25 tests, 1 skipped (`--guard-idle`) |
| `bash tests/run-runtime.sh --network` | Passed: 24 tests, 1 skipped (external `developers.openai.com` check) |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 17 tests, including the budget checks above and Codex's own sandbox |
| `git diff --check` | Passed |

**Windows** (operator, 2026-11-22). Windows WSL 3.0.5.0, kernel 6.18.58.1-1,
Landlock ABI 7. The Podman Desktop machine `podman-machine-default` uses the
`cgroupfs` manager, with Ubuntu running. The checkouts were snapshots of this
branch and of `sandbox-container` in `C:\Work`.

| Step | Result |
| --- | --- |
| Setup from `codex-container.ps1`: provider networking with the account method, host CA trust with `/etc/ssl/certs/ca-certificates.crt`, permission bypass on, images refreshed, login postponed | The plan printed `enforced agent budgets: none`, the `cgroupfs` notices and the process rlimit for the agent (512) and the proxy (128). Images built in the machine, `Sandbox qualification: locally-qualified`, `Sandbox: ready`. The next step read `Next authentication action: codex-container.ps1 login --device-auth (or reuse your selected existing account state).`, with no distribution path |
| `codex-container.ps1 login --device-auth` from a project folder | Provider session with `openai-account`, Codex 0.169.0. Device code entered in the Windows browser, `Successfully logged in` |
| A Codex session | Codex listed the project with `rg --files` and read a file, then ended with Ctrl+C. A resumed session (`codex resume`) ended with `$LASTEXITCODE` 0. `podman ps -a` then listed no container |
| Codex's own sandbox: `$env:CODEX_CONTAINER_NETWORK = 'unrestricted'`, then `--container-shell -c "codex sandbox -- sh -c '...'"` | `CODEX_SANDBOX_RAN` and `CODEX_SANDBOX_WRITE_DENIED`, exit status 0; `denied-file` was not created. Bubblewrap works in the machine's rootless engine |
| `windows-validate.ps1 -Checkout C:\Work\codex-container -Install -StopMachine`, Windows PowerShell 5.1 | 55 passed, 0 failed, 1 skipped (restricted mode without a prepared installation, because setup saved provider). Installer, user `PATH`, uninstall, stopped machine, a distribution started by WSL alone, the restart with Podman, "Offline qualification", "Offline session" (`blocked`), "Redirected input" and "One engine for sessions and the machine" passed |
| The same without `-Install -StopMachine`, PowerShell 7.7.0 | 43 passed, 0 failed, 3 skipped |
| API method, with a dummy key: `$env:OPENAI_API_KEY`, then `--container-shell -c 'echo "$OPENAI_API_KEY"'` | The provider session used `openai-api` and printed the value. A real-key model request is unavailable. The setup output of this step was not sent back |

Notes:

- **`raw.githubusercontent.com` is denied in provider sessions.** Codex
  0.169.0 tries to reach it during a session, and the proxy refuses it
  (`policy-denied`), as the `openai-account` profile requires. The session is
  unaffected.
- **The `transport-closed` diagnostic.** At session end, the
  `recent protected egress diagnostics` line with `transport-closed` is the
  behavior already recorded on Linux.
- **A shared setup prompt prints its fallback text letter by letter.** For a
  profile without shared directories, such as Codex's, the state-mode prompt
  reads `shared n, o,  , o, t, h, e, r configuration`. The shared
  `setup/setup.py` joins the string `'no other'` instead of a one-item tuple,
  since 2026-11-07, on Linux too. It is cosmetic and is left to a reference
  fix.
- **The machine keeps the method of the last setup.** The operator reruns
  setup to return to the account method.

The installed launcher core, setup and guard change, so installations rerun
`--container-setup`.

## Adoption of `sandbox-ref-36`: 2026-11-26

Change `adopt-sandbox-ref-36`, from `sandbox-ref-28` directly. It takes in
`sandbox-ref-29` to `sandbox-ref-36`:
- host Podman delegation is replaced by a session container engine: sessions
  never receive the host Podman API, and a session whose toolchain library
  holds images gets a private rootless engine;
- toolchains are provisioned by catalog name, without maintenance consent;
- the engine's chroot capability, its `-immutable` base pin and engine labels
  read on every Podman version;
- a restricted session's interfaces are checked in its network namespace;
- the process rlimit is set inside each container, by its first process;
- the runtime test portability fixes;
- systemd in nested containers, and the engine image's capability label.

Copied from `sandbox-container` tag `sandbox-ref-36` (commit `ce2c9d2`):
- updated: `launcher/core.sh`, `launcher/windows/bootstrap.sh`,
  `launcher/windows/core.ps1`, `network/README.md`,
  `network/agent_budgets.py`, `network/agent_profile.py`,
  `network/proxy_hardening.py`, `network/qualification_probe.py`,
  `network/qualification_records.py`, `network/qualify.py`,
  `network/session.py`, `setup/common.py`, `setup/launch.py`,
  `setup/setup.py`, `setup/smoke.py`, `setup/toolchains.py`,
  `tests/fake_podman.py`, `tests/guard_runtime_fixture.py`,
  `tests/network_fixture.py`, `tests/test_alignment.py`,
  `tests/test_guard.py`, `tests/test_launcher.py`,
  `tests/test_network_feasibility.py`, `tests/test_qualification.py`,
  `tests/test_session.py`, `tests/test_setup.py`, `tests/test_toolchains.py`,
  `tests/test_windows_bootstrap.py` and `tests/windows/shim_tests.ps1`;
- added: the eight `launcher/engine/` files, `setup/engine.py`, the six
  `setup/toolchain-catalog/` entries, `tests/guard_terminal_probe.py` and
  `tests/test_engine.py`.

The `tests/test_reference_copy.py` manifest moved to the tag. The thin Windows
entry, `.gitattributes` and the runtime image's build context (`Containerfile`,
`.containerignore`, `network/relay.py`, `network/mux.py`) are unchanged.

Codex's own changes, with Claude's adoptions of the same range as the model:
- `tests/test_wrapper.py`: the delegation cases check that no combination
  mounts a Podman socket, the help names the removal, and the permission case
  varies only the bypass. The refusal of a leftover `CODEX_CONTAINER_PODMAN=1`
  stays in the shared `tests/test_launcher.py`;
- `tests/test_runtime.py`: the leftover opt-in is refused, the remapped-socket
  case runs without delegation, the child bind case is gone, and the
  per-container process rlimit case and the four `SessionEngineTests` cases
  are added;
- `tests/test_network_runtime.py`: the fixture installs the engine from
  `engine.INPUTS` and the toolchain catalog; the leftover opt-in and offline
  engine cases, the proxy budget rule and its crowd case, and the portable
  terminal case are added. The interrupted-creation case waits up to 60 s for
  its interception and 25 s for the interrupted client;
- `tests/test_setup_wrapper.py` and `tests/test_setup_runtime.py`: Claude's
  changes (no delegation question, the real profile, the engine, toolchain and
  proxy setup tags);
- `tests/run-runtime.sh`: the socket comes from a Unix `CONTAINER_HOST` or the
  runtime directory, without the delegation override. `--shared` gains
  `test_engine`, `test_toolchains`, `test_windows_bootstrap` and
  `test_windows_enter`, so it runs every shared module except `test_setup`;
- `README.md`, `AGENTS.md` and `docs/setup.md`: the delegation sections give
  way to the launch service, the session engine, the container tests,
  toolchains on Windows and the schema 3 migration.

Two Codex test defects that the WSL run found were fixed on the branch:
- `f1bef8c`: `test_qualification_probe_receives_no_codex_arguments` appended a
  second `qualification-input` answer to the synthetic control, which answers
  it itself since `sandbox-ref-34`. The control printed two lines, and the
  session helper refused them ("invalid fixed qualification input");
- `da0285c`: `tests/test_setup_wrapper.py` set no `XDG_RUNTIME_DIR`, so
  setup's default endpoint was the host's own
  `/run/user/1000/podman/podman.sock`. With that socket present, the managed
  rerun case probed it through the fake podman and failed its no-call check.
  The fixture now gives every case an empty private runtime directory.

### Repository checks in the development environment (task 2.8)

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_engine tests.test_toolchains tests.test_image_pins tests.test_wrapper tests.test_setup_wrapper` | 141 tests, 74 failures and 36 errors, all in `test_toolchains`, `test_wrapper` and `test_setup_wrapper` with "Unsafe protected path" or "state directory must be private": this environment's storage refuses `chmod` (drvfs, mode 777). `test_engine`, `test_image_pins` and the copy and alignment tests passed. The three modules passed on WSL (task 3.1) |
| The runtime suites without an engine | `test_runtime` (21 tests) and `test_network_runtime` (27 tests) skipped |
| `ast` parse of the changed test modules, `bash -n tests/run-runtime.sh`, `git diff --check` | Passed |
| `openspec validate adopt-sandbox-ref-36 --strict` | Only the inherited warning "Fixed engine hardening exceptions" (over 500 characters, as in the reference) |

### WSL (task 3.1)

The operator ran `bash tools/adoption-run.sh ../codex-container
sandbox-ref-28 sandbox-ref-36` from `sandbox-container` on WSL2 x86_64
`6.18.58.1-microsoft-standard-WSL2`:
- Podman 4.9.3 with crun 1.14.1, the `systemd` manager with
  `[cpu memory pids]`;
- 117 GB free on `/`, Python 3.12.3.

The checkout was a native clone of branch `adopt-sandbox-ref-36` at `4ee25bd`,
beside the reference checkout. The runtime image `localhost/codex-cli:latest`
(`8dbc6c66b85c`, as built in the `sandbox-ref-28` adoption), the guard
toolchain `localhost/codex-guard-toolchain:development` (`101d7cadcd1c`) and
the pinned alpine sample image were present. The runner built
`localhost/codex-cli-engine:latest` with `podman build --pull=never`:
`5f8a47ee207e`, the engine image that the reference and Claude built from
`sandbox-ref-36` on this host. Its `io.containers.capabilities` label reads
`SETUID,SETGID,SYS_CHROOT,CHOWN`.

| Entry | First run (`4ee25bd`, 72 minutes) | Rerun |
| --- | --- | --- |
| `bash tests/run-runtime.sh --shared` | 412 tests, 35 skipped, 4 failures in 710 s: the timing-sensitive shared `test_lifetime_notice_preserves_status` (boundary attempts 5 to 7) and `test_ignored_signals_force_owned_removal` (`INT`, 1.9 s against 3.5 s) | `--only shared,wrapper` at `f1bef8c`: passed, 412 tests, 35 skipped, in 517 s |
| `bash tests/run-runtime.sh --setup` | Passed: 93 tests | |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests. The 98 image tags were identical before and after the mode | |
| `bash tests/run-runtime.sh --qualification` | Passed: 34 tests | |
| `bash tests/run-runtime.sh --wrapper` | 124 tests, 1 skipped, 2 failures in 934 s: `test_ignored_signals_force_owned_removal` (`INT`, 2.1 s) and `test_qualification_probe_receives_no_codex_arguments` (fixed in `f1bef8c`) | Passed: 124 tests, 1 skipped, in 515 s |
| `bash tests/run-runtime.sh` | Passed: 21 tests, 2 skipped: `test_process_rlimit_counts_per_container` and `test_engine_process_rlimit_counts_per_container`, because the engine does not use the process rlimit fallback. The other three `SessionEngineTests` cases passed with the new engine image | |
| `bash tests/run-runtime.sh --network-feasibility` | Passed: 1 test | |
| `bash tests/run-runtime.sh --guard` | Passed: 25 tests, 1 skipped (`--guard-idle`), the terminal tests included | |
| `bash tests/run-runtime.sh --network` | Passed: 27 tests in 1360 s, 2 skipped: the proxy crowd case (the engine does not use the process rlimit fallback) and the external `developers.openai.com` check. The terminal case and `test_interrupted_and_failed_creation_recovers_both_roles` passed | |
| `python3 -m unittest tests.test_setup_wrapper -v` (host Python, `SANDBOX_TEST_TMPDIR` on a private directory) | 9 tests, 1 failure: `test_managed_rerun_reviews_saved_defaults_without_inheriting_launch_values` (fixed in `da0285c`) | At `da0285c`: passed, 9 tests |

The 35 skips of `--shared` are the cases that its container cannot run, which
other modes ran: the two sibling-checkout checks, the drive-root case, seven
qualification runtime cases (`--qualification`), 24 guard cases (`--guard`)
and the feasibility case (`--network-feasibility`). The first run's timing
failures are the shared tests already recorded as timing-sensitive under load
in the reference and in Antigravity, OpenCode and Pi; the rerun ran a third
faster. No log contains `Capabilities requested` or `level=error`.

### Release risk: the Windows entry

`launcher/windows/` changed, and development cannot reproduce the entry
against a real Podman machine faithfully. The shared Windows modules passed in
`--shared`; the entry was not run on a Windows host. The smoke test after the
release, with the updated installation, is
`.\tools\windows-validate.ps1 -Checkout <the Windows checkout>` from
`sandbox-container`, on Windows PowerShell 5.1. It should report no failed
case, the refusal of saved delegation by the bootstrap, and a passing
"Session with library images". A defect it finds gets its own change.

### Not run

- The Rocky 9 lab host: one host is the rule (`docs/propagation.md`, step 3).
  The reference ran its suites on WSL and on the Rocky 9 lab host before
  tagging (`sandbox-container` record "Reference tag `sandbox-ref-36`").
- The systemd runtime cases, the systemd sample recipe and its pin check stay
  in the reference. Their evidence is the reference's
  `test_systemd_runs_in_nested_containers` and
  `test_engine_cgroup_delegation_in_sessions`, which passed on both hosts.
- The runner from inside a Codex session.
- Installations and real use: not part of the validation.

The installed launcher core, setup and guard change, and setup builds the
engine image, so installations rerun `--container-setup`.

## Adoption of `sandbox-ref-37`: 2026-11-30

Change `adopt-sandbox-ref-37`, from `sandbox-ref-36`. It takes in the
reference's `add-read-only-dependency-mirror`,
`fix-mirror-build-context-and-windows-profiles`,
`fix-mirror-python39-verify-and-wrapper-test` and
`declare-engine-image-capabilities`:
- the read-only dependency mirror: `mirror` mode, `/mirror/` beside CONNECT in
  `provider` mode, `--container-mirror` with the `rocky9` and `al2023` catalog
  and custom profiles, and `.sandbox-mirrors.json`;
- mux protocol 2 (`MUX_PROTOCOL = 2`) and guard revision
  `abi3-seccomp-mux-v2`, both in `network/revisions.py`, which the relay now
  imports.

Copied from `sandbox-container` tag `sandbox-ref-37` (commit `be37568`):
- updated: `launcher/core.sh`, `launcher/windows/core.ps1`,
  `network/.containerignore`, `network/Containerfile`, `network/README.md`,
  `network/control.py`, `network/guard.c`, `network/mux.py`,
  `network/policy.py`, `network/proxy.py`, `network/qualification_probe.py`,
  `network/qualification_proxy.py`, `network/qualification_records.py`,
  `network/qualify.py`, `network/relay.py`, `network/revisions.py`,
  `network/session.py`, `setup/common.py`, `setup/launch.py`,
  `setup/setup.py`, `setup/smoke.py`, `setup/toolchains.py`,
  `tests/mux_fault_boundary.py`, `tests/test_alignment.py`,
  `tests/test_guard.py`, `tests/test_launcher.py`, `tests/test_mux.py`,
  `tests/test_network_policy.py`, `tests/test_qualification.py`,
  `tests/test_session.py`, `tests/test_setup.py`, `tests/test_toolchains.py`
  and `tests/windows/shim_tests.ps1`;
- added: `network/mirror.py`, `network/mirror_cache.py`,
  `network/mirror_metadata.py`, `network/mirror_policy.py`,
  `network/mirror_settings.py`, `setup/mirrors.py`,
  `setup/mirror-catalog/al2023.json`, `setup/mirror-catalog/rocky9.json`,
  `tests/test_dependency_mirror.py` and `tests/test_mirror_profiles.py`.

The `tests/test_reference_copy.py` manifest moved to the tag
(`be3756828e78aef03770ad8ad9d273051bfe2311`). The thin Windows entry and
`.gitattributes` are unchanged.

Codex's own changes:
- the runtime image's build context: `Containerfile` copies
  `network/revisions.py` beside `relay.py` and `mux.py`, and `.containerignore`
  admits it;
- `tests/test_image_pins.py`: the build-context case expects the third relay
  input, and the reference's `BuildContextTests` with its helpers check that
  every copied Python file's local imports are copied and admitted. With the
  old `COPY` line in a scratch copy it fails with
  `network/mux.py imports uncopied local module revisions`;
- `tests/test_runtime.py`: the build-context case places and expects
  `network/revisions.py`;
- `tests/test_network_runtime.py`: the fixture installation gets
  `setup/mirrors.py` and `setup/mirror-catalog/`, and the protocol readiness
  case replaces ` mux=2` with ` mux=1`;
- `tests/test_setup_runtime.py` and `tests/test_setup_wrapper.py`: the
  `mirror` questionnaire (authentication only in `provider` and
  `unrestricted`, the mirror acknowledgement, the egress runtime directory in
  `mirror` and `provider`), the `abi3-seccomp-mux-v2` revision, the historical
  readiness line without ` tls={ENFORCEMENT}`, a saved `mirror` mode and the
  four-mode refusal message;
- `tests/test_wrapper.py`: `tail()` skips the relay's leading
  `--mirror-with-provider` or `--mirror-only` switch, so the four provider
  cases compare Codex's arguments again. Without it they failed on the switch;
- `tests/run-runtime.sh`: `--shared` gains `test_dependency_mirror` and
  `test_mirror_profiles`, so it still runs every shared module except
  `test_setup`;
- `README.md`, `docs/setup.md`, `AGENTS.md` and `docs/network-contract.md`:
  the mirror mode and library, the client settings, the request-visibility
  notice, the image refresh for mux protocol 2, the three relay inputs and the
  parity row.

### Working session

Guarded Linux/WSL2 session: `CONTAINER_HOST=tcp://127.0.0.1:2375`, Podman
client 4.3.1 against server 6.2.0, rootless `cgroupfs`, kernel
`6.6.87.2-microsoft-standard-WSL2`, host Python 3.11.2, OpenSpec 2.0.0. The
workspace is drvfs (mode 777), and `$HOME` and `/tmp` are `noexec`. Host unit
runs used `SANDBOX_TEST_TMPDIR` on a new workspace directory. Container sweeps
ran offline with the checkout at its own path, `--userns=keep-id`, and a
private executable `0700` tmpfs as `SANDBOX_TEST_TMPDIR` and `HOME`.

| Check | Result |
| --- | --- |
| Host Python 3.11.2, from `tests/`: `test_reference_copy`, `test_alignment`, `test_image_pins`, `test_dependency_mirror` | Passed: 57 tests (5, 21, 9 and 22), the npm install case and `BuildContextTests` included. The dotted `tests.` form cannot import `sandbox_profile`, on `main` too |
| Host Python 3.11.2: `test_mirror_profiles` | 14 tests, 1 failure and 7 errors, all "Unsafe protected path": the drvfs workspace refuses `chmod`, as recorded for `test_toolchains` and `test_wrapper` in the `sandbox-ref-36` adoption. Passed in both container sweeps |
| `localhost/docgen:1.0.0` (`3c88e2a8b4e7`, Python 3.12.3): `python3 -B -m unittest discover -s tests` | 629 tests, 86 skipped, 2 errors. The errors are `test_alignment.LineEndings`, because the image has no `git`; they passed on the host. Skips: `test_runtime` 21, `test_network_runtime` 27, `test_guard` 24, `test_qualification` 8, `test_setup_runtime` 2, and one each in `test_alignment`, `test_dependency_mirror` (no npm), `test_network_feasibility` and `test_reference_copy` |
| Rocky Linux 9 (`c7307cfbcff9`, Python 3.9.25): `test_mirror_profiles`, `test_dependency_mirror` (`RequestTests`, `UpstreamTests`, `VerifiedUpstreamTests`, `CacheTests`), `test_setup`, `test_setup_wrapper`, `test_wrapper`, `test_toolchains`, `test_engine`, `test_image_pins` | Passed: 246 tests (14, 20, 94, 9, 12, 68, 20 and 9), none skipped |
| `bash -n codex-container.sh launcher/core.sh agent/launcher.sh tests/run-runtime.sh`, `py_compile` of the changed test modules, `git diff --check`, `openspec validate adopt-sandbox-ref-37 --strict` | Passed |
| Scratch archive of `adopt-sandbox-ref-37`, then `openspec validate --specs` and `--specs --strict` | Merged `+14, ~22, -0`; all 13 specs passed. With `--strict`: 0 errors and the 23 long-requirement warnings of `main`, which flag the same 8 specs as on `main`; the new `dependency-mirror` passes. The archive's spec sync matched the CLI's merge |
| `bash tests/run-runtime.sh --shared` | Unavailable in the session: `localhost/codex-cli:latest` is absent and the session has no network to build it. The shared modules passed in the unit runs above |
| `bash tests/run-runtime.sh --setup` | Unavailable (no runtime image). `test_setup` passed in discovery and on Python 3.9.25 |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable (no runtime image); the module skipped in discovery |
| `bash tests/run-runtime.sh --qualification` | Unavailable (`localhost/codex-cli:latest` and `localhost/codex-guard-toolchain:development` absent); the contract cases passed in discovery |
| `bash tests/run-runtime.sh --wrapper` | Unavailable (no runtime image). `test_wrapper`, `test_setup_wrapper` and `test_launcher` passed in discovery, and the first two on Python 3.9.25 |
| `bash tests/run-runtime.sh` | Unavailable (no runtime image); `test_runtime` skipped in discovery |
| `bash tests/run-runtime.sh --network-policy` | Unavailable (no runtime image); `test_network_policy` passed in discovery |
| `bash tests/run-runtime.sh --mux` | Unavailable (no runtime image); `test_mux` passed in discovery |
| `bash tests/run-runtime.sh --guard` | Unavailable (no guard toolchain image); `test_guard` skipped in discovery |
| `bash tests/run-runtime.sh --network` | Unavailable (no runtime image); `test_network_runtime` skipped in discovery |
| `tools/shellcheck.sh`, `tools/powershell.sh` | Unavailable: the tool images are absent, and the session has no `shellcheck` or `pwsh` |
| `tools/mirror-validate.sh`, `tools/mirror-validate.ps1`, `tools/windows-validate.ps1` | Unavailable: they need the runtime images, network access to the mirror upstreams, or a Windows host |

On Python 3.9, `test_dependency_mirror.ConfinedTransportTests` cannot run. It
drives the relay and the mux, and the mux's `asyncio.timeout` needs Python 3.11
(`network/mux.py` uses it on `main` too). The readiness wait times out, and
Python 3.9's executor shutdown then waits without bound for the thread blocked
on the readiness pipe: the first sweep stalled there. The reference's own
Python 3.9 sweep runs the same four classes. The relay and the mux run only in
the images: the runtime image's Debian bookworm Python is 3.11, and the egress
image is the official Python image. `ConfinedTransportTests` passed on the host
and in `docgen`.

### Reference evidence for `sandbox-ref-37`

From the `sandbox-container` records "Reference tag `sandbox-ref-37`" and
"Dependency mirror delta validation scripts", at `be37568`:
- native Rocky Linux 9 (`tnetlabadm001`, Python 3.9.25, Podman 5.8.0):
  `tools/mirror-validate.sh` 22 passed, 0 failed, 0 skipped, and
  `tools/shellcheck.sh` and `tools/powershell.sh` passed;
- WSL: `tools/mirror-validate.sh` 21 passed, 0 failed, 1 skipped;
- Windows PowerShell 7.7.0 Core: `tools/mirror-validate.ps1` 23 passed,
  0 failed, 1 skipped;
- still pending in the reference: the runner modes at `sandbox-ref-37` on both
  hosts, and Windows PowerShell 5.1.

### Finding for the reference

`core_build_inputs_hash` in the shared `launcher/core.sh` (line 799) hashes
`Containerfile`, `.containerignore`, `network/relay.py` and `network/mux.py`,
but not `network/revisions.py`, which the runtime image copies since this
adoption. A later release that changes only `network/revisions.py` would leave
an old runtime image labelled current. It has no effect at `sandbox-ref-37`:
the `Containerfile` and `network/mux.py` change too, so the hash changes. The
file is shared, so the fix belongs in `sandbox-container` under a new tag; it is
not changed here.

### Follow-up after closure

- On WSL or the native Linux host, after `codex-container --container-setup`
  with image refresh, from `sandbox-container`:
  `bash tools/adoption-run.sh /mnt/d/Workspace/sandboxes/codex-container sandbox-ref-36 sandbox-ref-37`
  (on a native clone, its own path): pending.
- On WSL and on native Rocky Linux 9, from `sandbox-container`:
  `bash tools/mirror-validate.sh ../codex-container`, provider and `/mirror/`
  coexistence included: pending.
- From `sandbox-container`, on a host with the tool images:
  `bash tools/shellcheck.sh ../codex-container` and
  `bash tools/powershell.sh ../codex-container`: pending.
- On a Windows host, after `.\codex-container.ps1 --container-setup` with
  image refresh, from `sandbox-container`:
  `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>` on Windows
  PowerShell 5.1, and `.\tools\mirror-validate.ps1 -Checkout <the Windows checkout>`
  on Windows PowerShell 5.1 and PowerShell 7: pending.

Mux protocol 2 and the guard revision changed, so installations rerun
`--container-setup` with image refresh.

## Hashing the relay revision module and naming `mirror` (`complete-sandbox-ref-37-alignment`): 2026-11-30

The change closes two gaps of the `sandbox-ref-37` adoption.

- **Staleness hash:** the shared core's fixed `build-inputs-hash` list names
  `Containerfile`, `.containerignore`, `network/relay.py` and `network/mux.py`,
  but the runtime image also copies `network/revisions.py`. Codex's agent part
  now has an `agent_build_args` hook that declares the revision module as an
  agent build input, as Pi's does.
- **Mode lists:** the spec requirements that enumerate the restricted modes now
  name `mirror`: the immutable runtime image identity, proxy image acquisition,
  local qualification, the restricted environment, shell mode, and Codex's
  native sandbox override and protected arguments. The build-context
  requirement names the revision module, and the `network-egress` purpose names
  the dependency mirror mode. The behavior comes from the shared core, which
  treats every mode but `unrestricted` as restricted.

`tests/test_wrapper.py` computes the expected label with the revision input.
It also adds:
- a case where changing only `network/revisions.py` refuses the image as stale
  with rebuild guidance, before any `create`, `build` or `pull`;
- a `mirror` case: the relay's `--mirror-only` switch, `--no-daemon` and the
  sandbox override without the provider-only overrides, and no
  `OPENAI_API_KEY`;
- `mirror` in the restricted shell case.

Same session and sweep setup as the `sandbox-ref-37` adoption above.

| Check | Result |
| --- | --- |
| Host Python 3.11.2, from `tests/`: `test_alignment`, `test_reference_copy`, `test_image_pins` | Passed: 35 tests (21, 5 and 9) |
| `localhost/docgen:1.0.0` (Python 3.12.3): `test_wrapper` | Passed: 14 tests, the two new cases included |
| `localhost/docgen:1.0.0`: `test_launcher`, `test_setup_wrapper` | Passed: 124 tests |
| Rocky Linux 9 (`c7307cfbcff9`, Python 3.9.25): `test_wrapper`, `test_setup_wrapper` | Passed: 23 tests, none skipped |
| Mutation in a scratch copy: hook removed and the expected label without the revision input | `test_revision_input_change_requires_runtime_image_rebuild` failed: the launch after the change exited 0 instead of 1 |
| `bash -n codex-container.sh agent/launcher.sh launcher/core.sh`, `py_compile tests/test_wrapper.py`, `git diff --check`, `openspec validate complete-sandbox-ref-37-alignment --strict` | Passed |
| Scratch archive, then `openspec validate --specs` and `--specs --strict` | Merged `+0, ~9, -0`; all 13 specs passed. With `--strict`: 0 errors and the 23 warnings of `main` |
| `test_wrapper` on the host | Not run: the drvfs workspace refuses `chmod`, as recorded for the `sandbox-ref-36` adoption |
| Runner modes, ShellCheck, PSScriptAnalyzer | Unavailable, for the reasons recorded in the `sandbox-ref-37` adoption above |

The reference's `core_build_inputs_hash` still omits `network/revisions.py`
for wrappers without such a hook. The fix belongs in `sandbox-container` under
a new tag; the core skips duplicate inputs, so Codex's hook stays correct after
it.

Follow-up after closure:

- On WSL or the native Linux host, after `codex-container --container-setup`
  with image refresh, from `sandbox-container`:
  `bash tools/adoption-run.sh /mnt/d/Workspace/sandboxes/codex-container sandbox-ref-36 sandbox-ref-37`,
  with the runtime image built with the revision input in its label: pending.

## Adoption of `sandbox-ref-38`: 2026-11-30

Copied from `sandbox-container` tag `sandbox-ref-38` (commit `8f5495a`,
`8f5495a6a12b4698e106ebdf0103dafed30811a4`):
- modified (13): `network/mirror.py`, `network/mirror_policy.py`,
  `setup/common.py`, `setup/mirrors.py`, `setup/toolchain-catalog/go.json`,
  `setup/toolchain-catalog/maven3.9.json`,
  `setup/toolchain-catalog/node24.json`,
  `setup/toolchain-catalog/python3.13.json`,
  `setup/toolchain-catalog/rust.json`, `setup/toolchains.py`,
  `tests/test_dependency_mirror.py`, `tests/test_mirror_profiles.py`,
  `tests/test_toolchains.py`;
- added (4): `setup/mirror-catalog/crates-io.json`,
  `setup/mirror-catalog/maven-central.json`, `setup/mirror-catalog/npm.json`,
  `setup/mirror-catalog/pypi.json`;
- removed (0).

The `tests/test_reference_copy.py` manifest moved to `sandbox-ref-38`
(`8f5495a6a12b4698e106ebdf0103dafed30811a4`). No changes to `Containerfile`,
`.containerignore`, `network/Containerfile`, `network/.containerignore`,
`agent/launcher.sh`, `codex-container.ps1`, `.gitattributes`, or Codex's
per-agent tests were required (`tests/test_network_runtime.py` already copies
`setup/mirror-catalog/` recursively).

Codex's own updates:
- `README.md`, `AGENTS.md`, `docs/setup.md`, `docs/network-contract.md`:
  current-state references moved to `sandbox-ref-38` by `propagate.py`;
  updated `README.md` catalog profile comment and `docs/setup.md`
  (`Dependency mirror profiles`) for optional Go `sumdb` origins (including
  `https://sum.golang.org/`, local HTTP `200` on `/sumdb/sum.golang.org/supported`,
  UTF-8 `latest` probing, strict-ancestor `404` probes, and a sample Go
  profile), the four opt-in public language catalog profiles (`maven-central`,
  `pypi`, `npm`, `crates-io`), silent omission of uninstalled default-toolchain
  `registries`, and refreshing installed catalog toolchains with
  `codex-container --container-toolchain add <name>`; updated Codex's parity
  row in `docs/network-contract.md`.

### Working session

Guarded Linux/WSL2 working session (`CONTAINER_HOST=tcp://127.0.0.1:2375`,
rootless `cgroupfs`, kernel `6.6.87.2-microsoft-standard-WSL2`, host Python
`3.11.2`, drvfs `/mnt/d/`). Containerized private-storage suites ran as UID
`1000:1000` on private `0700` tmpfs (`/work`, `/sandbox-test-tmp`) inside
offline `localhost/docgen:1.0.0` (Python `3.12.3`) and Rocky Linux 9
(`c7307cfbcff9`, Python `3.9.25`). No real credentials or model requests were
used.

| Check | Result |
| --- | --- |
| `bash -n codex-container.sh launcher/core.sh agent/launcher.sh tests/run-runtime.sh`, `py_compile`, `git diff --check`, `openspec validate adopt-sandbox-ref-38 --strict` | Passed (0 errors, 0 warnings) |
| Host Python `3.11.2`: `tests.test_reference_copy`, `tests.test_alignment`, `tests.test_image_pins`, `tests.test_agent_profile`, `tests.test_dependency_mirror` (with real `npm`) | Passed: 83 ran, 82 passed, 1 skipped (native-ancestor skip on drvfs), 0 failed (includes `LineEndings`, `BuildContextTests`, sibling tag byte-identity check, Go separate `sumdb` origin, UTF-8 `sum.golang.org` tree-head verification, strict-ancestor `404` probes, and confined `Proxy`/`relay` transport) |
| `localhost/docgen:1.0.0` (Python `3.12.3`, private `0700` tmpfs): full unit discovery `python3 -B -m unittest discover -s tests` | 638 ran: 549 passed, 87 skipped (opt-in real-engine runtime tests + 1 `npm`-absent test), 0 failures; the only 2 errors are `FileNotFoundError: 'git'` in `test_alignment.LineEndings` (both passed on host above) |
| Rocky Linux 9 (`c7307cfbcff9`, Python `3.9.25`, private `0700` tmpfs): 15 host-runnable modules (`test_mirror_profiles`, `test_dependency_mirror` non-confined classes, `test_toolchains`, `test_setup`, `test_setup_wrapper`, `test_wrapper`, `test_session`, `test_qualification`, `test_image_pins`, `test_agent_profile`, `test_platform`, `test_windows_bootstrap`, `test_windows_enter`, `test_engine`, `test_tls_client_hello`) | Passed: 364 ran, 356 passed, 8 skipped, 0 failures, 0 errors |
| `bash tests/run-runtime.sh --shared` | Unavailable in the working session (`localhost/codex-cli:latest` absent from session image store); covered by full unit discovery in `docgen:1.0.0`, host Python `3.11.2`, and Rocky 9 Python `3.9.25` above |
| `bash tests/run-runtime.sh --setup` | Unavailable in the working session (`localhost/codex-cli:latest` absent from session image store); `test_setup` and `test_setup_wrapper` passed in `docgen:1.0.0` and Rocky 9 Python `3.9.25` |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable in the working session (`localhost/codex-cli:latest` absent from session image store) |
| `bash tests/run-runtime.sh --qualification` | Unavailable in the working session (`localhost/codex-cli:latest` and `localhost/codex-guard-toolchain:development` absent from session image store); `test_qualification` passed in discovery and on Python `3.9.25` |
| `tools/shellcheck.sh ../codex-container`, `tools/powershell.sh ../codex-container` | Unavailable in the working session (pinned ShellCheck and PSScriptAnalyzer images absent offline) |

Reference evidence for the byte-identical shared files at `sandbox-ref-38`
(`8f5495a`, recorded in `sandbox-container/docs/validation.md`):
- Windows 11 + Podman Machine (`mirror` mode, at `c140b41`):
  `.\sandbox-container.ps1 --container-install` refresh, `--container-mirror add`/`verify`
  of `go-public` rev `2` (`sumdb` `https://sum.golang.org/`, narrow `module_prefixes`),
  live `go get github.com/google/uuid` (`v1.6.0`) with `GOSUMDB=sum.golang.org`
  intact, and unapproved `go get github.com/pkg/errors` (`403 Forbidden`) passed.

### Follow-up after closure

- on WSL or the native Linux host, from sandbox-container: `bash tools/adoption-run.sh /mnt/d/Workspace/sandboxes/codex-container sandbox-ref-37 sandbox-ref-38`: pending.
- On WSL or native Rocky Linux 9 (after refreshing `codex-container --container-setup` images), from `sandbox-container`:
  - `bash tools/shellcheck.sh ../codex-container` and `bash tools/powershell.sh ../codex-container`: pending.
  - `bash tools/mirror-validate.sh ../codex-container` (including live `go get` and `provider` + `/mirror/` coexistence): pending.
- On a Windows host (after running `.\codex-container.ps1 --container-install` / `--container-setup` with image refresh), from `sandbox-container`:
  - `.\tools\mirror-validate.ps1 -Checkout <the Windows codex-container checkout>` on Windows PowerShell 5.1 and PowerShell 7: pending.

## Adoption of `sandbox-ref-54`: 2026-12-03

`sandbox-ref-54` is the release the operator picked for the wrappers' adoption. It covers `sandbox-ref-39` to `sandbox-ref-54`. Codex adopts it second, after the Claude pilot. Copied from `sandbox-container` tag `sandbox-ref-54` (commit `c712cd3`, `c712cd3b3eff0175f8ba767ebc940c52bdeb98f2`) with `tools/propagate.py` (dry run on a clean clone, then `--apply`):
- modified (36): `launcher/core.sh`, `launcher/engine/containers.conf`, `launcher/windows/core.ps1`, `network/Containerfile`, `network/README.md`, `network/agent_profile.py`, `network/build-guard.sh`, `network/control.py`, `network/guard-build.Containerfile`, `network/guard.c`, `network/guard_seccomp.h`, `network/mirror_policy.py`, `network/platform_check.py`, `network/proxy.py`, `network/qualification_peer.py`, `network/qualification_records.py`, `network/qualification_runtime.py`, `network/qualify.py`, `network/revisions.py`, `network/session.py`, `setup/common.py`, `setup/mirrors.py`, `setup/setup.py`, `setup/toolchains.py`, `tests/fake_podman.py`, `tests/test_alignment.py`, `tests/test_engine.py`, `tests/test_guard.py`, `tests/test_launcher.py`, `tests/test_mirror_profiles.py`, `tests/test_network_policy.py`, `tests/test_platform.py`, `tests/test_qualification.py`, `tests/test_session.py`, `tests/test_setup.py`, `tests/test_toolchains.py`;
- added (3): `launcher/macos/entry.py`, `launcher/macos/guest.py`, `tests/test_macos_launcher.py`;
- removed (12): `setup/mirror-catalog/al2023.json`, `setup/mirror-catalog/crates-io.json`, `setup/mirror-catalog/maven-central.json`, `setup/mirror-catalog/npm.json`, `setup/mirror-catalog/pypi.json`, `setup/mirror-catalog/rocky9.json`, `setup/toolchain-catalog/go.json`, `setup/toolchain-catalog/java21.json`, `setup/toolchain-catalog/maven3.9.json`, `setup/toolchain-catalog/node24.json`, `setup/toolchain-catalog/python3.13.json`, `setup/toolchain-catalog/rust.json`.

The `tests/test_reference_copy.py` manifest moved to the tag. Current-state references moved: `AGENTS.md` 1, `docs/setup.md` 1, `docs/network-contract.md` 4 (13 kept). The tool also rewrote the historical sentence in `docs/setup.md` that names the tag where multiplex protocol 2 arrived; this adoption restored it to `sandbox-ref-38`.

Codex's own updates:
- **`codex-container.sh`:** the reference entry's Darwin dispatch. The file equals the `sandbox-ref-54` reference entry with the wrapper's name.
- **Rendered documentation:** `README.md` (1556 lines before, 234 now) and `docs/{linux,macos,mirrors,security,toolchains,windows}.md` are rendered from the reference templates. The Codex-specific facts the templates do not carry are in the new `agent/readme-notes.md`, which the rendered `README.md` includes as "Codex Notes". Generic details that only the old `README.md` held, and that the templates leave out, were not carried over (the operator's decision). The section map is below.
- **Links:** `docs/setup.md` points to `docs/toolchains.md` and to the Windows CA section of `docs/windows.md` instead of removed README sections. The `Containerfile` comment still holds: the notes keep the heading "Updating pinned image inputs".
- **Narrow perimeter** (`docs/propagation.md` of the reference, first adoption):
  - `tests/run-runtime.sh`: `--wrapper` runs `test_wrapper.py` only, and the `--shared` mode with its module list is gone;
  - `tests/test_network_runtime.py` keeps the eight cases the reference's `docs/launcher-test-map.md` keeps for Codex, plus `test_provider_uses_real_proxy_and_cleans_resources`, which the shared `tests/test_guard.py` instantiates by name. It drops the other 18 reference-covered cases and three helpers only they used;
  - its installation copies every path of `qualification_records.SHARED_CODE` instead of a hand-written list and the removed catalogs. The new `NetworkRuntimeInstallation` case checks that list;
  - both runtime suites give the workspace a random suffix, and `RuntimeTests` sets `TMPDIR` to its native volume;
  - `migration_notes()` of the reference's `tools/propagate.py` reports nothing left.
- **Found during apply:**
  - `tests/run-runtime.sh` did not reach the session container engine: it accepted only a Unix `CONTAINER_HOST` or the runtime directory's socket, and a bare reported path. It now finds the socket as the reference's and Claude's runners do (operator's decision). Before that, every runtime mode stopped in 1 s with `dial unix /run/user/1000/podman/podman.sock: connect: no such file or directory`;
  - `tests/test_wrapper.py`: `test_qualification_probe_receives_no_codex_arguments` failed with `invalid offline qualification scratch paths`, because the `sandbox-ref-54` offline probe runs only in the gate's canonical scratch tree. The case now builds that tree, as the reference's launcher test does;
  - `tests/test_runtime.py`: `test_containerized_caller_with_remapped_socket` failed on this engine, which reports the socket as `unix:///run/user/1000/podman/podman.sock`. The case now accepts the URL form as well (operator's decision).
- **`AGENTS.md`:** the macOS entry, the rendered documentation, no bundled catalog, `test_macos_launcher.py` in the shared list, the image update procedure in the Codex notes, and Testing Guidelines that follow the adoption checklist.
- **Specs:**
  - 9 modified requirements and the removed one still equalled the reference's `sandbox-ref-38` text and take its `sandbox-ref-54` text with Codex's names;
  - 22 are added, 7 of them in the new `macos-launcher` capability, and the released-name retry goes to `container-session`;
  - 7 changed reference requirements are merged by hand with Codex's own wording; Codex's "Resource budgets are verified, not assumed" stays as it is, because the reference's edit touches a scenario Codex does not have;
  - Codex's own documentation requirements name the rendered file that holds each fact;
  - one added requirement inherits the reference's over-500-character warning under `--strict`.

### Working session

Windows Podman Machine on WSL2 6.6.87.2, Linux x86_64, 4 CPUs, network open. Session engine Podman 6.2.0 with the `cgroupfs` cgroup manager, reached at `tcp://127.0.0.1:2375`. Host Python 3.11.2 with Git, `docgen:1.0.0` (Python 3.12.3), Rocky 9 (Python 3.9.25).

Images:
- **`localhost/codex-cli:latest`:** `d80de06919c7`, `build-inputs-hash` `1479823ddbb74379502aba1084947e3568f0bdf99b562486573a8c85b54fc728`, Codex CLI 0.169.0 and OpenSpec 2.0.0. It was built in 238 s by `CODEX_CONTAINER_NETWORK=unrestricted CODEX_CONTAINER_MAINTENANCE=1 ./codex-container.sh --container-build`, run from a runner container on a copy of the checkout, because the launcher refuses the session's TCP endpoint.
- **`localhost/codex-guard-toolchain:development`:** `41079716986b`, built from `network/guard-build.Containerfile` from the cache. It is identical to the reference's and Claude's toolchain images.
- **The engine image:** not built. This session cannot nest a rootless engine.

Checklist from the plan (map sha256 `f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b`): the unit entry, then `--setup-runtime`, `--qualification`, `--wrapper`, the default mode and `--network`, all in full, because `network/agent_profile.py` changed in the range.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` (host, private `SANDBOX_TEST_TMPDIR`) | 47 tests, OK, 1 skip (`native protected ancestors required; set SANDBOX_TEST_STATE_ROOT`) |
| Unit discovery in Docgen | 685 tests in 657 s, 68 skips. Two errors are `git` missing from the image (`test_alignment.LineEndings` twice); they pass on the host. One failure was the qualification probe case above, before its fix; afterwards `tests.test_wrapper` passed in Docgen (14 tests) |
| `bash tests/run-runtime.sh --wrapper` | Before the probe fix, alone: 14 tests, 1 failure (the probe case). After it, in parallel with `--setup-runtime`: 14 tests, OK, in 64 s; no `test_launcher` case runs |
| `bash tests/run-runtime.sh --qualification` | In parallel: 48 tests, OK, in 332 s |
| `bash tests/run-runtime.sh` (default) | In parallel: 17 tests in 227 s, 16 passed, `SessionEngineTests` skipped (`prepare localhost/codex-cli-engine:latest in the engine first`). `test_containerized_caller_with_remapped_socket` failed on the `unix://` socket URL, also alone; after its fix it passed alone (1 test in 6 s). The suite has no CA case: the sessions of the 16 passing cases ran with the new `TMPDIR` |
| `bash tests/run-runtime.sh --network` | In parallel: 10 tests in 713 s. `test_actual_codex_shell_tool_with_synthetic_responses_api` passed (Codex 0.169.0 against the synthetic Responses API through the production proxy), and so did Codex's native sandbox failing closed under the guard, the permission modes and API key, the leftover delegation, the real proxy lifecycle, the TLS destination binding and the installation case. `test_real_documentation_mcp_through_the_production_proxy` skipped (`contacts developers.openai.com; set SANDBOX_EXTERNAL_TESTS=1`). Two failed on the load: the invocation fixture build timed out after 60 s, and the documentation MCP case stopped at `controlled TLS probe ended early`. Alone, both passed (2 tests in 285 s) |
| `bash tests/run-runtime.sh --setup-runtime` | `test_unrestricted_fresh_setup_and_shell` passed. `test_fresh_provider_new_terminal_rerun_offline_and_failed_update` hit a PTY prompt timeout in parallel, while setup pulled the engine base. Alone it built the images and stopped at `the qualification container engine did not answer as a rootless engine`: unavailable in the session |
| Static checks | `git diff --check`, `bash -n` (entry, agent part, core, runner), `bash ../sandbox-container/tools/shellcheck.sh .`, `render_docs.py --target . --tag sandbox-ref-54 --check`, the Python 3.9 compile of the three changed suites, and `openspec validate adopt-sandbox-ref-54` passed |

Parallel load: two waves on the session engine, each mode on a Haiku subagent: `--qualification`, `--network` and the default mode, then `--wrapper` and `--setup-runtime`. The first attempt of the first wave stopped before any test, on the runner's socket lookup fixed above. The second wave's subagents stopped on a usage limit before reporting; their logs were read directly. Each report was checked against its log, and every failure was rerun alone, one mode at a time; both results are above. The candidate tags the interrupted setup case left (`:setup-1199b8c1…`), an untagged build and the pulled engine base were removed afterwards.

Unavailable in the session:
- the engine image and its cases (`SessionEngineTests`);
- setup with the engine's qualification (the provider setup case);
- `bash ../sandbox-container/tools/powershell.sh .` (the pinned PowerShell image is not prepared);
- budget enforcement (the `cgroupfs` engine applies no cgroup limits);
- `test_real_documentation_mcp_through_the_production_proxy`, which needs its external opt-in.

### README section map

Each section of the 1556-line `README.md` before this adoption, and where its content lives now. "Dropped" marks generic details the reference's templates leave out (design D2, the operator's decision).

| Old section | Where it lives now |
| --- | --- |
| Title and introduction | `README.md` introduction and "Network Modes" |
| Enable rootless Podman on the host | `docs/linux.md` "Prerequisites" |
| Enable the launch service; With a systemd user session; Without systemd; Verify the launch service | `docs/linux.md` "Enable the Launch Service" |
| Usage; First run: guided setup | `README.md` "Quick Start"; `docs/setup.md`; device-code sign-in in "Codex Notes" |
| Direct operator launches | `docs/linux.md` "Protected Installation & Direct Launches" and "Arguments, Environment & Image Builds"; `README.md` "Everyday Usage"; argument forwarding, the alias, OpenSpec skills and `CODEX_YOLO` in "Codex Notes"; the shutdown bound in `--container-help`. Dropped: the naming and collision details, the shutdown timings beyond help, the build context's relay exceptions. Host pulls and build `RUN` steps outside runtime filtering stay in `docs/network-contract.md` "Limits" |
| Container tests | `docs/toolchains.md` "Container Tests & Session Container Engine" |
| Using Git worktrees | `docs/security.md` "Workspace & Git Worktrees" |
| Persistent state and isolation | `docs/security.md` "State, Identity & Mounts"; the isolated home's own sign-in and sessions in "Codex Notes". Dropped: the `chmod 700` correction and the encryption note |
| Host CA trust | `docs/mirrors.md` "Trusting a Host CA" |
| Network modes; Restricted prerequisites | `README.md` "Network Modes"; `docs/linux.md`; `docs/network-contract.md`; offline and mirror without the OpenAI API in "Codex Notes" |
| Dependency mirror | `docs/mirrors.md`; `docs/setup.md` |
| Operator build inputs | `network/README.md` "Operator build inputs"; `docs/linux.md` |
| Qualification | `docs/linux.md`; `docs/security.md`; `docs/network-contract.md` |
| Provider mode | `README.md` authentication table and provider-mode limit; profiles, `openai-api-docs`, the documentation MCP host, sign-in and the provider overrides in "Codex Notes"; policy revision in `docs/network-contract.md` |
| Codex's own sandbox | "Codex Notes" |
| Windows with Podman machine; Trusting a host CA on Windows; Toolchains on Windows; Install as a command | `docs/windows.md`; the Windows device-code sign-in in "Codex Notes" |
| Mounts and security; Session hardening, budgets and lifetime | `docs/security.md`; `CODEX_YOLO` in "Codex Notes" |
| Toolchains; Managing the library; Recipes; Images | `docs/toolchains.md`; reviewed recipes in the standalone toolchain repositories (the bundled catalog is removed); Codex's protected variables in "Codex Notes" |
| Telling the agent | "Codex Notes" (`AGENTS.md` line) |
| Shared sandbox components and the agent profile | `AGENTS.md`; the reference's `docs/propagation.md` |
| Included Tools | `docs/security.md` "Included Tools & Image Pinning"; Codex's pins in "Codex Notes" |
| Updating pinned image inputs | "Codex Notes", same heading, which the `Containerfile` comment cites |
| Verification | `AGENTS.md` "Testing Guidelines"; `docs/validation.md` |

### Follow-up after closure

- On WSL and on the native Linux host, with the release: `bash tools/adoption-run.sh ../codex-container sandbox-ref-38 sandbox-ref-54` from `sandbox-container`: pending.
- On Windows PowerShell 5.1: `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>` from `sandbox-container`: pending.
- On Apple Silicon with rootless libkrun: setup and launch through the Darwin dispatch, with the `docs/macos.md` checklist: pending.
- After the five adoptions: copy Codex's parity row into `sandbox-container` and the other wrappers: pending.

## Adoption of `sandbox-ref-55`: 2026-12-03

Copied from `sandbox-container` tag `sandbox-ref-55` (commit `2239158`, `22391588aaca1e6d65092c23850324059a534f8a`) with `tools/propagate.py --apply` (via a disposable `sandbox-container`-named clone with `sandbox-ref-54` recreated at `c712cd3b3eff0175f8ba767ebc940c52bdeb98f2`, because the local reference checkout lacked the `sandbox-ref-54` tag ref):
- modified (9): `launcher/core.sh`, `launcher/macos/entry.py`, `launcher/macos/guest.py`, `launcher/windows/core.ps1`, `setup/launch.py`, `setup/setup.py`, `tests/test_macos_launcher.py`, `tests/test_setup.py`, `tests/windows/shim_tests.ps1`;
- added: none; removed: none; not adopted: none; review lines: none; migration notes: none.

The `tests/test_reference_copy.py` manifest moved to `sandbox-ref-55` (`22391588aaca1e6d65092c23850324059a534f8a`) while keeping `SIBLING = ROOT.parent / 'sandbox-container'`. Current-state references moved: `AGENTS.md` (1), `docs/setup.md` (1), `docs/network-contract.md` (4 moved, 1 kept). Rendered guides updated: `README.md`, `docs/macos.md`, `docs/windows.md`.

Codex's own updates:
- **`docs/setup.md`, `agent/readme-notes.md`, `AGENTS.md`:** documented basic (`--container-setup`) vs advanced (`--container-advanced-setup`) setup, Codex's basic `provider`/`openai-account`/`CODEX_YOLO` defaults, persistent independent `provider`/`mirror` acknowledgements in `<installation>/network-acknowledgements.json`, Windows `--container-install` / advanced optional login / machine CA bundle path, and the updated requirement coverage table; re-rendered `README.md` with `tools/render_docs.py`.
- **`tests/test_setup_wrapper.py`:** routed full-questionnaire PTY tests to `--container-advanced-setup`, extended standalone/pipe/mixed-argument and `--container-help` precedence tests for `--container-advanced-setup`, and added `test_basic_pty_reuses_acknowledgement_after_failed_refresh` and `test_basic_requires_a_verified_service_without_asking_or_mutating`.
- **`tests/test_setup_runtime.py`:** routed `setup_run` to `--container-advanced-setup`, checked `network-acknowledgements.json` before queueing the provider/mirror acknowledgement answer on repeated runs, and asserted persistence of `network-acknowledgements.json`.
- **Unchanged (already aligned at `sandbox-ref-54`):** `codex-container.sh` (Darwin dispatch) and `tests/test_runtime.py` (`RuntimeTests.setUp` sets `TMPDIR` to the native volume, matching `fix-runtime-ca-staging-path`).

Working session: Linux `aarch64` (`7.2.11-300.fc45.aarch64`), rootless Podman `6.2.0` (`cgroupfs`) at `CONTAINER_HOST=tcp://127.0.0.1:2375`, host Python `3.11.2`; restricted network (no outbound container registry or PowerShell Gallery access).

Checklist map: `tools/test-areas.json sha256 f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b`.

| Check | Result |
| --- | --- |
| `SANDBOX_TEST_TMPDIR=<private directory> python3 -B -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile -v` (host Python 3.11.2) | Passed: 47 tests, 46 ok, 1 skipped (`test_protected_path_and_writable_overlap`, needs native protected ancestors via `SANDBOX_TEST_STATE_ROOT`; passed in both container runs below) |
| `SANDBOX_TEST_TMPDIR=<private directory> python3 -B -m unittest tests.test_setup_wrapper -v` (host Python 3.11.2) | Passed: 11 tests, 0 skipped (also passed in `docgen:1.0.0` and Rocky Linux 9 below) |
| `localhost/docgen:1.0.0` (`Python 3.12.3`, non-root `--userns=keep-id`, native tmpfs `SANDBOX_TEST_TMPDIR`/`SANDBOX_TEST_STATE_ROOT`): `tests.test_agent_profile`, `tests.test_setup_wrapper`, `tests.test_macos_launcher`, `tests.test_image_pins`, `tests.test_setup_runtime` | Passed: 62 tests, 60 ok, 2 skipped (`SetupRuntime`, requires real rootless engine) |
| Rocky Linux 9 (`21dfb2320b56`, `Python 3.9.25`, non-root `--userns=keep-id`, native tmpfs): `py_compile` of all 9 changed Python files + `tests.test_agent_profile`, `tests.test_setup_wrapper`, `tests.test_macos_launcher`, `tests.test_image_pins`, `tests.test_setup_runtime` | Passed: 9/9 compiled cleanly; 62 tests, 60 ok, 2 skipped (`SetupRuntime`) |
| `git diff --check`, `bash -n codex-container.sh agent/launcher.sh launcher/core.sh tests/run-runtime.sh`, `python3 -I ../sandbox-container/tools/render_docs.py --target . --tag sandbox-ref-55 --check`, `openspec validate adopt-sandbox-ref-55 --strict` | Passed, clean, valid |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable in the working session (`localhost/codex-cli:latest` absent from session engine image store; session has no outbound registry network to build it) |
| `bash tests/run-runtime.sh --qualification` | Unavailable in the working session (`localhost/codex-cli:latest` and `localhost/codex-guard-toolchain:development` absent; no outbound registry network) |
| `bash tests/run-runtime.sh --wrapper` | Unavailable in the working session (`localhost/codex-cli:latest` absent; running `tests.test_wrapper` directly on the `aarch64` host passes `WrapperTests`, while `RestrictedTests` hits the known `aarch64`-host vs `x86_64`-fixture architecture mismatch in `tests/fake_podman.py`) |
| `bash tests/run-runtime.sh` | Unavailable in the working session (`localhost/codex-cli:latest` absent; no outbound registry network) |
| `bash tests/run-runtime.sh --network` | Unavailable in the working session (`localhost/codex-cli:latest` and `localhost/codex-guard-toolchain:development` absent; no outbound registry network) |
| `bash ../sandbox-container/tools/shellcheck.sh .` | Unavailable in the working session (`docker.io/koalaman/shellcheck@sha256:b9389b73…` absent; DNS lookup to `registry-1.docker.io` unavailable offline) |
| `bash ../sandbox-container/tools/powershell.sh .` | Unavailable in the working session (`localhost/sandbox-tools-powershell:*` absent; `curl` to `www.powershellgallery.com` returned HTTP 502 in restricted session) |

Parallel execution: host Python 3.11.2, `localhost/docgen:1.0.0`, and Rocky Linux 9 (`21dfb2320b56`) ran in parallel on `flash` subagents (`docgen:1.0.0` and Rocky Linux 9 shared the session Podman engine). An initial container wave ran as `uid=0` (expected root-user setup refusals and missing `git`); both container images were rerun in parallel as non-root (`--userns=keep-id --user "$(id -u):$(id -g)"`) with native `tmpfs` temporary/state storage and passed cleanly. Every subagent report was verified against its full log.

Not rerun here (fixture-only shared suites covered by the SHA-256 pin in `tests/test_reference_copy.py` and the reference record in `sandbox-container/docs/validation.md` for `sandbox-ref-55`): `--setup`, `--guard`, `--mux`, `--network-policy`, `--network-feasibility`. (An exploratory run of `tests.test_setup` in this `aarch64` session reproduced only the baseline `aarch64`-host vs `x86_64`-fixture architecture mismatch, fixed-context SELinux mount, read-only container `HOME`, and session `AF_UNIX`/virtiofs limits already documented in `sandbox-container/docs/validation.md` at `sandbox-ref-55`.)

### Follow-up after closure

- on WSL or the native Linux host, from `sandbox-container`: `bash tools/adoption-run.sh ../codex-container sandbox-ref-54 sandbox-ref-55`: pending.
- on Apple Silicon with rootless `libkrun` Podman Machine (`codex-container.sh` already carries the Darwin dispatch from `sandbox-ref-54`): verify `--container-setup`, `--container-advanced-setup`, and session launch using the `docs/macos.md` checklist: pending.
- on a Windows host, from `sandbox-container`: `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>`, on Windows PowerShell 5.1: pending.
- after the five wrapper adoptions: copy Codex's parity row into `sandbox-container` and the other wrappers: pending.

## Adoption of sandbox-ref-57 (2026-12-04)

Adopted `sandbox-container` `sandbox-ref-57` (`f09d90b3e4d3a397a811429db69a77bbf476b805`)
from `sandbox-ref-55`. Propagation updated 24 shared files, added
`launcher/macos/machine.py` and `launcher/windows/machine.ps1`, and updated
the reference manifest. The two thin entries already matched the tag. The
adoption includes the dedicated desktop machine, host state and preferences,
managed bootstrap qualification, and private CA staging on SELinux.

The propagation checklist used `tools/test-areas.json` with SHA-256
`f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b`.
Shared fixture-only suite evidence and its limits are in the
[`sandbox-ref-57` release validation](../../sandbox-container/docs/validation.md#release-sandbox-ref-57-2026-12-04).
The working session used Linux aarch64 `7.2.11-300.fc45.aarch64`, Python 3.11.2,
Podman 4.3.1 client, and a rootless Podman 6.2.0 service with Netavark and
`cgroupfs`. Independent host suites ran in parallel with separate private,
absolute workspace test directories. The two lint wrappers, five runtime
modes, and Rocky Linux compile shared the engine sequentially.

| Check | Result |
| --- | --- |
| `python3 -B -m unittest -v tests.test_reference_copy tests.test_alignment tests.test_agent_profile tests.test_network_runtime.NetworkRuntimeInstallation` | 48 passed, including the sibling tag comparison and protected installation inventory. |
| `python3 -B -m unittest -v tests.test_setup_wrapper` | 12 passed. The new PTY test recovered `openai-api` and isolated state preferences, accepted the host CA handoff once, and preserved the active release and `preferences.json` after a synthetic candidate smoke failure. |
| Codex qualification identities with simulated engine replies | Six identity cases and four failure-cleanup cases passed for `openai-account` and `openai-api`. The real fingerprint code selected the expected policies, read the CA through a single read-only mount, bound its hash, and removed the private stage after success, label failure or probe failure. The harness also exercised CA trust disabled and SELinux disabled. |
| `python3 -m py_compile tests/test_setup_wrapper.py tests/test_setup_runtime.py` | Passed on session Python 3.11.2 and Rocky Linux 9.8 Python 3.9.25. |
| `python3 -B -m unittest -v tests.test_wrapper` (supplemental host run) | The fixture advertises `amd64` by default, which conflicts with the session's `aarch64`. With an in-memory architecture correction, the nine remaining mirror/provider subcases hit `EPERM` at `socket(AF_UNIX)`. Direct socket creation fails the same way. |
| `bash -n` | Passed for all 12 shell scripts, including `codex-container.sh`, `agent/launcher.sh`, `launcher/core.sh`, and `tests/run-runtime.sh`. |
| `git diff --check`, `openspec validate adopt-sandbox-ref-57 --strict`, `tools/render_docs.py --check` | Passed. |
| `python3 -I ../sandbox-container/tools/propagate.py --checklist . sandbox-ref-55 sandbox-ref-57` | Passed. The manifest on the adoption branch pins the new tag. |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable, exit 125 before test discovery. |
| `bash tests/run-runtime.sh --qualification` | Unavailable, exit 125 before test discovery. |
| `bash tests/run-runtime.sh --wrapper` | Unavailable, exit 125 before test discovery. |
| `bash tests/run-runtime.sh` | Unavailable, exit 125 before test discovery. |
| `bash tests/run-runtime.sh --network` | Unavailable, exit 125 before test discovery. |
| `bash ../sandbox-container/tools/shellcheck.sh .` | Unavailable, exit 125 on both attempts. Podman could not resolve `registry-1.docker.io` to fetch the pinned ShellCheck image. |
| `bash ../sandbox-container/tools/powershell.sh .` | Unavailable, exit 1 on both attempts. PowerShell Gallery returned HTTP 502 for PSScriptAnalyzer 1.24.0, before the analyzer and shim tests ran. |

The runner prerequisites `localhost/codex-cli:latest` and
`localhost/codex-guard-toolchain:development` were absent. All five modes
stopped at the runtime image, with the localhost registry refusing `[::1]:443`.
The new runtime test covers refusal before Codex starts, automatic qualification
on switching to `openai-api`, piped input, and report reuse on eligible engines.
The host simulation verified the identity and CA handling for both profiles.

### Follow-up after closure

- On native Linux or WSL, run `bash tools/adoption-run.sh ../codex-container sandbox-ref-55 sandbox-ref-57` from `sandbox-container` with the prepared images.
- On Apple Silicon with rootless `libkrun`, verify basic and advanced setup with host CA import, cold launch and automatic qualification, overlapping sessions, host-backed configuration, and last-session shutdown.
- On Windows PowerShell 5.1 and 7, verify install, cold launch, host-backed configuration, and last-session shutdown. Run `tools/windows-validate.ps1` on PowerShell 5.1.
- On both desktop platforms, verify machine recreation with `preferences.json` and optional toolchain restore.
- Verify ChatGPT device-code sign-in and a separate real-key `openai-api` session as operator checks.
- After the five wrapper adoptions, update the cross-repository parity rows.


## 2026-12-07 — Update shared `node:22-bookworm-slim` base digest

- **Change:** `update-node-22-bookworm-slim-base` (workspace root OpenSpec change)
- **Base image:** updated `Containerfile` `FROM` from `docker.io/library/node:22-bookworm-slim@sha256:4b150b48b4116e2a22f2c39cc27025fbf4f153e2078fd3b14d159fdb5c7279da` (Node.js 22.23.4) to `docker.io/library/node:22-bookworm-slim@sha256:be979e5523c76fa4d5ca4ebd3099078f220aa47ec39c48ad5b5df9314debd6eb` (Node.js 22.23.5, multi-arch `linux/amd64` + `linux/arm64`, created `2026-11-24`). `CODEX_VERSION=0.173.0`, `OPENSPEC_VERSION=2.3.0`, and all shared `hull-core` files remain unchanged.
- **Checks executed:** `python3 -B -m unittest tests.test_image_pins tests.test_alignment tests.test_reference_copy` — **35/35 OK** (0 skipped, 0 failures).
- **Host build & runtime verification:** Operator rebuilt all Hull images on the host with the new base digest; active container runtime verified `node --version` = `v22.23.5` and `openspec --version` = `2.3.0`.

## Adoption of `hull-ref-6`: 2026-12-08

Copied from `hull-core` tag `hull-ref-6` (commit `77241a2`): `launcher/core.sh`, `launcher/macos/entry.py`, `launcher/windows/core.ps1`, `setup/common.py`, `tests/sandbox_profile.py`, `tests/test_alignment.py`, `tests/test_launcher.py`, `tests/test_macos_launcher.py`, `tests/test_setup.py`, `tests/windows/shim_tests.ps1`, `.github/scripts/package_release.py`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `tests/test_release_packaging.py`.
Added `VERSION` (`1.0.0`), `CHANGELOG.md` (`[1.0.0]`), `.github` to `CLOSED_DIRECTORIES` in `tests/test_reference_copy.py`, and synchronized `docs/network-contract.md` parity rows. The `tests/test_reference_copy.py` manifest moved to the tag.
Checklist map: `tools/test-areas.json sha256 98170a496ecc4c568f3e1e2a5c36f96191a4026201c12871f3e9c4d0c5cad569`.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private> PYTHONPATH=tests python3 -B -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile tests.test_image_pins tests.test_release_packaging` | Passed (64 ran, 1 skipped `test_protected_path_and_writable_overlap`) |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed |
| `git diff --check` | Passed |
| `bash ./hull-jade.sh --hull-version` | Passed (`hull-jade 1.0.0`) |
| `python3 -I -B .github/scripts/package_release.py --tag v1.0.0` + `sha256sum -c SHA256SUMS` | Passed |
| `bash tests/run-runtime.sh --setup-runtime`, `--qualification`, `--wrapper`, default, `--network` | Unavailable offline in session (no local runtime/toolchain images or network) |

Follow-up after closure:
- on WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-jade hull-ref-5 hull-ref-6`: pending
- copy the Darwin dispatch from the reference Bash entry into the wrapper Bash entry, then verify setup and launch on Apple Silicon with rootless `libkrun` using the `docs/macos.md` checklist: pending
- on a Windows host, from `hull-core`: `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>`, on Windows PowerShell 5.1: pending
