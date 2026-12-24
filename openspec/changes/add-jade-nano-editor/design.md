# Design

## Context

See `proposal.md` for motivation and `specs/runtime-image/spec.md` for the added requirement.

The current state:

- **Recipe.** `Containerfile` installs the Debian tools in one `RUN` step on the digest-pinned `node:24-bookworm-slim` base. Fetches run over verified HTTPS, bootstrapped from the base image's Node.js roots and the optional `build-ca` secret. The same step installs the pinned Codex CLI (`ARG CODEX_VERSION`) with npm, then cleans up. `nano` is absent from the package list. `hull-jade` has no `.hadolint.yaml`.
- **Editor variables.** The shared launcher sets `EDITOR=nano` and `VISUAL=nano` for every session (`launcher/core.sh`, the container environment). The shared `tests/test_launcher.py` asserts it. `align-wrapper-specs` removed the reference's default-editor requirement, so the image recipe sets neither variable.
- **Session homes.** `/hull-home` is writable in every mode today: a fresh per-session `noexec` directory in the shared state mode, the private state directory with `HULL_JADE_STATE_DIR`. The archived `hull-core` design `2026-10-21-runtime-image-editor` added `unset historylog` when the home was read-only, so that nano would not warn on every start.
- **Family recipes.** `hull-core`, `hull-amber` and `hull-opal` append `echo 'unset historylog' >> /etc/nanorc`. `hull-cobalt` appends the same directive with `printf`. `hull-quartz` and `hull-slate` install `nano` without it.
- **Tests.** `tests/test_image_pins.py` checks pins, transport, the working directory and the build context. It has no Debian package list check, unlike `hull-quartz` and `hull-slate` (`TOOLSET`). `tests/test_runtime.py` `test_tools_and_codex_sandbox_without_capabilities` runs Git, Bubblewrap and `codex sandbox` in a real session as the mapped user.
- **Spec alignment.** `runtime-image` is a product capability (`hull-core` `tools/spec-classes.json`), so its requirements keep the reference's text, and `container-session` is the wrapper's own. The exception's `reference` digest `7e215bda…` equals the normalized digest of the delta requirement, computed with the reference's `tests/spec_alignment.py` and `hull-jade`'s profile. `hull-jade`'s own tests do not read `openspec/reference-exceptions.json` before the `hull-ref-23` adoption. `hull-core` `tools/propagate.py ../hull-jade hull-ref-22 HEAD` reads it, together with `hull-jade`'s main specs.
- **Session limits.** `--hull-build` and `./test.sh` refuse the session's TCP engine. The session engine cannot start a nested engine (`newuidmap`). At most two containers run at once. Building the image needs network access for the base image, Debian packages and the Codex npm package.

## Goals / Non-Goals

**Goals:**

- `nano` runs in every Jade session, so the editor that the launcher names exists.
- The product spec matches the reference for this requirement, with no exception left behind.
- Credential-free tests reject a recipe without `nano` or without the `nanorc` line, and a runtime test proves that `nano` runs.

**Non-Goals:**

- Changing the shared launcher, the editor variables, other wrappers or `hull-core`. Aligning `hull-quartz`'s and `hull-slate`'s `nanorc` handling is out of scope.
- Changing the base digest, `CODEX_VERSION`, the network policy or any shared file copied from `hull-core`.
- Fixing rendered documentation. The `hull-core` template line in `docs/security.md` that says no npm package is installed is outside this change.

## Decisions

### 1. Install `nano` in the existing package step

Add `nano` between `less` and `patch` in the alphabetized `apt-get install --no-install-recommends -y` list. It reuses the verified-HTTPS bootstrap and the repository-version policy of the other Debian tools. It adds no download channel, image input or layer. `nano` is the family's editor, and the launcher already names it.

**Alternatives:**

- `vim-tiny` or `vim` would contradict `EDITOR=nano` and the reference requirement.
- A toolchain library recipe would leave the editor that the launcher names missing from sessions without that toolchain.

### 2. Append `unset historylog` to `/etc/nanorc`

In the same step, right after `rm -f /tmp/apt-bootstrap-ca.pem`, add `&& echo 'unset historylog' >> /etc/nanorc`, the exact line of `hull-core`, `hull-amber` and `hull-opal`. The image then does what the reference image does: nano keeps no search or replace history.

- **Read-only homes.** This reason no longer applies: the session home is writable.
- **Isolated state.** With `HULL_JADE_STATE_DIR`, a history log would persist the user's search and replace strings under `/hull-home/.local/share/nano/` in the state directory. The wrapper has no use for that data.
- **No cost.** If Debian's default `/etc/nanorc` leaves `historylog` unset, the line changes nothing. Either way, a user's own `~/.nanorc` still applies after the system file.

The line comes after the bootstrap cleanup and before the Codex install, so the transport mutations of `test_insecure_transport_recipes_are_rejected` keep their anchors. The `install()` helper of `test_mutated_recipes_are_rejected` keeps its `apt-get clean` anchor. Neither `echo` nor the redirect adds a hadolint finding.

**Alternative:** omit the line, as `hull-quartz` and `hull-slate` do. That is rejected because it leaves the Jade image unlike the reference image for no gain. The family-wide difference remains, and this change does not settle it.

### 3. Add no `ENV EDITOR` or `ENV VISUAL`

The shared launcher sets both in every session and is the single source. An image value would be a second source, and the requirement that once required it was removed in `align-wrapper-specs`. `hull-core`'s `Containerfile` still sets both, but that is outside this change.

### 4. Check the package list and the `nanorc` line in the recipe tests

- **Package list.** In `tests/test_image_pins.py`, add a `TOOLSET` tuple. It lists the packages that the `runtime-image` requirements name: the common toolset, `bubblewrap`, `python3` and `nano`. `violations()` reports each package missing from the `apt-get install` list, read from the joined recipe text up to the next `&&`.
- **`nanorc` line.** `violations()` also requires `echo 'unset historylog' >> /etc/nanorc` in the step that runs the install, after it.
- **Mutations.** `test_mutated_recipes_are_rejected` gains `missing nano package` (the `        nano \` line removed) and `missing nanorc line` (the `echo` line removed). Each must yield a violation that names the missing item.

This follows the `TOOLSET` precedent of `hull-quartz` and `hull-slate`. It also gives the existing scenario "Common toolset" a credential-free check, at the cost of one tuple.

**Alternative:** check only `nano`. That is rejected because the parser is the same and the toolset scenario would stay untested.

### 5. Prove `nano` in a real session

Extend `test_tools_and_codex_sandbox_without_capabilities` in `tests/test_runtime.py`. The session script prints markers that the test asserts:

- `NANO_OK` after `nano --version` exits 0;
- `EDITOR_OK` when `command -v "$EDITOR"` resolves to `/usr/bin/nano` and `VISUAL` is `nano`;
- `NANORC_OK` when the last `set`/`unset historylog` directive in `/etc/nanorc` is `unset historylog`;
- `UID=<id -u>`, which the test compares with the runner's `os.getuid()`, so the check runs as the mapped non-root user.

The case already runs on the read-only image root with the session's mounts. It needs no new fixture and only one session container, which fits the two-container limit.

### 6. Remove the exception in the implementation, and sync the spec at archive time

The implementation removes the `omitted` entry from `openspec/reference-exceptions.json`. The Coordinator syncs the delta into `openspec/specs/runtime-image/spec.md` when it archives the change. A spike in a disposable local clone under `.scratch/` answered what `propagate.py` reports in between (2026-12-24):

- **Question.** What does `python3 -I tools/propagate.py <clone> hull-ref-22 HEAD` from `hull-core` report before and after the sync?
- **Without the exception, before the sync:** `requirement work: 3`. The extra item is `runtime-image: A terminal editor is available in the runtime image: missing (before)`; exit 0.
- **After appending the delta to the main spec:** `requirement work: 2`, only the two `range` items of `align-nested-task-limit`; exit 0.
- **Departures.** The reference's `compare_checkout`, with a manifest built from `hull-core` `HEAD`, reports the same two `missing` departures for current `main` and for the synced clone. It reports no `omitted-present`, `stale-exception`, `unknown-exception` or `unneeded-exception`.

The intermediate report is therefore expected on the branch and is no defect. `hull-jade`'s own tests do not see it.

**Alternative:** keep the exception until the sync. The branch's `propagate.py` report would then stay at two items. Removing it at archive time would split the change's files between the Runner and the Coordinator. The removal also could not be checked before the merge, and a synced spec next to a leftover exception yields `omitted-present`. So the Runner removes the exception with the rest of the change, and the record notes the transient item.

## Risks / Trade-offs

- **[A larger image changes its identity and invalidates qualification evidence]** → Expected maintenance. Rebuild with exact `HULL_JADE_MAINTENANCE=1` and rerun setup or qualification before restricted sessions, as the migration plan says.
- **[Debian's default `nanorc` and the effect of the appended line are unverified in the session]** → The runtime test asserts the effective last directive. The Runner records `grep -n historylog /etc/nanorc` from the built image in the validation record.
- **[The image cannot be built in a restricted session]** → The Runner asks, through the Coordinator, for an unrestricted session as soon as it knows the session engine lacks `localhost/hull-jade:latest`. If none is granted, the build and runtime cases are recorded as unavailable with their reason, never as passes.
- **[`propagate.py` reports the requirement as missing until the archive sync]** → Expected and recorded (decision 6). The Coordinator syncs the spec before the merge, then checks that only the two `range` items remain.
- **[The hadolint image is not pinned, and `hull-jade` has no hadolint configuration]** → The criterion is relative: hadolint on `main`'s and the branch's `Containerfile` must give the same findings. The record names the image digest, or records hadolint as unavailable.

## Migration Plan

1. Implement the recipe, tests, exception removal, changelog and record on the branch `add-jade-nano-editor` (`tasks.md`).
2. **In the session:** build `localhost/hull-jade:latest` with `podman build --pull=never`. Pass the launcher's `build-inputs-hash` label and the `build-ca` secret; the default `CODEX_VERSION` of the recipe applies, because `agent_build_args` adds no build argument. Pull the pinned base by digest first. Then run the runtime and wrapper modes.
3. **Existing installations:** `HULL_JADE_MAINTENANCE=1 ./hull-jade.sh --hull-build`, then `./hull-jade.sh --hull-setup` or `--hull-qualify`. Managed launches requalify automatically when the identity changes. No state migration is needed.
4. **Rollback:** revert the recipe, test, exception and record commits, then rebuild and requalify the same way. Sessions return to a `nano`-less image, with `EDITOR=nano` unresolved as before.
