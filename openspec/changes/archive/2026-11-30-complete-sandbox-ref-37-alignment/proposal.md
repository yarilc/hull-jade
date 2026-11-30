# Proposal

## Why

The `sandbox-ref-37` adoption left two gaps in Codex.

- **Staleness hash:** the runtime image now copies `network/revisions.py`, but the shared core's `build-inputs-hash` covers only `Containerfile`, `.containerignore`, `network/relay.py` and `network/mux.py`. A release that changes only the revision module would leave an old runtime image labelled current.
- **Mode lists:** several Codex requirements still name only `offline` and `provider` as restricted modes, and the `network-egress` purpose omits `mirror`. The shared core already treats `mirror` as restricted.

Pi closed the same gaps in its own adoption.

## What Changes

- Codex's agent part gains an `agent_build_args` hook that declares `network/revisions.py` as an agent build input. The core adds that input to `build-inputs-hash`, so a change to the revision module makes the runtime image stale. The hook adds no build argument.
- `tests/test_wrapper.py`:
  - computes the expected label with the revision input;
  - checks that changing only `network/revisions.py` refuses the image with rebuild guidance;
  - adds a `mirror` case: the protected `--no-daemon` and sandbox override, without the provider-only overrides or an API key.

  The restricted shell case also covers `mirror`.
- Spec text names `mirror` where Codex's requirements list the restricted modes:
  - the immutable runtime image identity;
  - proxy image acquisition;
  - local qualification;
  - the restricted environment;
  - shell mode;
  - Codex's native sandbox override and protected arguments.

  The build-context requirement names `network/revisions.py`.
- The `network-egress` purpose names the read-only dependency mirror mode.
- `README.md` and `AGENTS.md` name the revision input in the staleness hash, name the fourth hook, and name `mirror` among the sessions that get the protected arguments.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `runtime-image`: freshness covers the revision module; the build context admits it; the immutable image identity and proxy image rules cover `mirror`.
- `container-session`: qualification, the restricted environment and shell mode cover `mirror`.
- `network-egress`: Codex's native sandbox override covers `mirror`.
- `shared-launcher`: the protected Codex arguments cover `mirror`, without the provider-only overrides.

## Impact

- **Code:** `agent/launcher.sh`, which is Codex's own file. No shared file changes. The reference's `core_build_inputs_hash` still lacks the revision module for wrappers without this hook. That fix belongs to `sandbox-container` under a new tag.
- **Tests:** `tests/test_wrapper.py`.
- **Docs:** `README.md`, `AGENTS.md`, `docs/validation.md` and the `network-egress` purpose.
- **Operators:** a runtime image built before this change has a label without the revision input, so it is refused as stale. Setup's image refresh rebuilds it; `sandbox-ref-37` already requires that refresh.
