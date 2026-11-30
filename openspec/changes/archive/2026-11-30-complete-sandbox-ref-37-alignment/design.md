# Design

## Context

- **The build hash:** the shared core computes `build-inputs-hash` over a fixed list:
  - `Containerfile`, `.containerignore`, `network/relay.py` and `network/mux.py`;
  - then the agent's `AGENT_INSTALL_FILES`;
  - then the `agent_build_inputs` that the optional `agent_build_args` hook returns.

  It skips duplicate entries. Codex defines no `agent_build_args` hook, so its hash stops at the fixed list, while its `Containerfile` also copies `network/revisions.py` since `sandbox-ref-37`. Pi declares `agent_build_inputs=(network/revisions.py)` from its hook.
- **Restricted modes:** the core treats every mode except `unrestricted` as restricted (`restricted=1`). `mirror` therefore already gets qualification, proxy-variable removal, the immutable runtime image ID and Codex's protected `--no-daemon` and sandbox override. `mirror` and `provider` share the egress image and runtime directory rules. Only the spec text lags.

## Goals / Non-Goals

**Goals:**

- A change to `network/revisions.py` alone makes the runtime image stale.
- Codex's requirements name `mirror` wherever they enumerate the restricted modes.

**Non-Goals:**

- Changing a shared file. The reference's fixed list stays as it is until `sandbox-container` fixes it under a new tag.
- New runtime behavior for `mirror`. The shared core already provides it.

## Decisions

### D1. Declare the revision input from Codex's agent part

Codex's `agent/launcher.sh` gains an `agent_build_args` hook. It returns no build argument and `agent_build_inputs=(network/revisions.py)`.

Alternatives considered:

- **Edit `core_build_inputs_hash`:** rejected, because shared files are never edited in a wrapper.
- **List the file in `AGENT_INSTALL_FILES`:** rejected. That list names extra installation files, and `network/` is already installed.
- **Wait for the reference:** leaves the gap open until the next tag.

The core skips duplicates, so the hook stays correct after the reference adds the file to its fixed list. A later adoption can then drop the hook.

### D2. Spec text follows the core, and tests cover `mirror` arguments

Only requirements whose text enumerates the restricted modes change. `tests/test_wrapper.py` gains a `run_mirror` helper, modelled on Pi's:

- `mirror` mode, the private runtime directory and an immutable egress image;
- no provider profile or policy.

The `mirror` case checks:

- the protected arguments;
- the relay's `--mirror-only` switch;
- the absence of the provider-only overrides and of `OPENAI_API_KEY`.

### D3. The `network-egress` purpose is edited in the main spec

A delta spec cannot change an existing capability's purpose, so task 3.1 edits it directly.

## Risks / Trade-offs

- **The hook is Codex's copy of a reference gap.** If the reference adds another local import to the runtime image, Codex needs another entry. `BuildContextTests` catches an uncopied import, but not an unhashed one.
- **Runtime images built before this change are refused as stale.** Setup's image refresh, which `sandbox-ref-37` already requires, rebuilds them.
