# Proposal

## Why

Every Jade session sets `EDITOR=nano` and `VISUAL=nano`, because the shared launcher injects them. The rendered `docs/security.md` lists `nano` among the image's tools, and `docs/linux.md` lists both variables among the session variables. The Codex runtime image does not install `nano`, so a Git commit without `-m`, `git rebase -i` and other editor-aware commands fail inside the session. `hull-jade` is the only wrapper whose image lacks `nano`. `align-wrapper-specs` therefore declared the reference requirement "A terminal editor is available in the runtime image" `omitted` in `openspec/reference-exceptions.json`, and the shared memory's open items list the gap as the candidate change "`hull-jade` image editor".

## What Changes

- Install Debian `nano` in the existing alphabetized, verified-HTTPS `apt-get install --no-install-recommends` step of `Containerfile`. In the same step, append `unset historylog` to `/etc/nanorc`, as `hull-core`, `hull-amber`, `hull-cobalt` and `hull-opal` do. Add no `ENV EDITOR` or `ENV VISUAL`, because the shared launcher already sets both in every session.
- Add the reference requirement "A terminal editor is available in the runtime image", with its scenario "Invoke nano", to `runtime-image`, using the reference text verbatim.
- Remove the `omitted` entry for that requirement from `openspec/reference-exceptions.json`.
- Add credential-free recipe checks and their mutations to `tests/test_image_pins.py`: the image's Debian package list, `nano` included, and the `nanorc` line. Extend the real runtime tool check in `tests/test_runtime.py` to run `nano --version` as the mapped non-root user and to read `/etc/nanorc`.
- Record the fix in `CHANGELOG.md` (`## [Unreleased]`, `Fixed`) and in a dated `docs/validation.md` entry.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `runtime-image`: add the reference requirement "A terminal editor is available in the runtime image", so the product capability matches the reference for this requirement and needs no exception.

`container-session`, the wrapper's own capability, does not change. Its "Runtime image entrypoint" requirement is unaffected, and the editor rule is a product rule that the reference states. Restating it there would duplicate a product requirement in an own capability, which `wrapper-spec-alignment` forbids. The `runtime-image` requirement "The runtime image provides the common toolset" keeps its text, which already says that `nano` has a requirement of its own.

## Impact

- **Image recipe.** `Containerfile` gains one Debian package and one `/etc/nanorc` line in the existing build step. The base digest, `CODEX_VERSION`, the trust bootstrap, the build secret and the cleanup stay unchanged.
- **Tests.** `tests/test_image_pins.py` and `tests/test_runtime.py` change. No shared file copied from `hull-core` changes.
- **Specs and exceptions.** The `runtime-image` delta and `openspec/reference-exceptions.json` change. Until the delta is synchronized into `openspec/specs/runtime-image/spec.md` at archive time, `hull-core` `tools/propagate.py ../hull-jade hull-ref-22 HEAD` reports the requirement as missing. After the sync it reports only the two `range` items of `align-nested-task-limit`.
- **Documentation.** `docs/security.md` and `docs/linux.md` are rendered from `hull-core` templates and already describe `nano`, `EDITOR` and `VISUAL`. They stay unchanged and become accurate. `docs/codex.md` and `agent/readme-notes.md` contain no tool inventory and stay unchanged.
- **Operators.** Existing installations need an authorized rebuild (`HULL_JADE_MAINTENANCE=1 ./hull-jade.sh --hull-build`) and a setup or qualification refresh (`./hull-jade.sh --hull-setup`), because the image identity changes. No state migration, launcher change or network policy change is needed.
- **Reference tag.** Merged before `hull-jade` adopts `hull-ref-23`, the change lets that adoption's spec check start without this exception, and the adoption's test edits land on top of it.
