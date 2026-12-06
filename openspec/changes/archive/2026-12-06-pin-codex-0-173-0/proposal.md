# Proposal

## Why

The `hull-jade` runtime image pins Codex CLI `0.169.0` (2026-11-13) and OpenSpec `2.0.0` (2026-11-11). Applying the agreed 72-hour soak rule on 2026-12-06 (cutoff `2026-12-03T03:00Z`) selects Codex CLI **`0.173.0`** (2026-12-01) and OpenSpec **`2.3.0`** (2026-12-02) as the newest stable releases at least 72 hours old. Codex `0.174.0` (2026-12-04) is below the cutoff; exact npm publication timestamps must be confirmed from a host with direct registry access before applying the pins (because this proposal was authored inside a restricted session without registry access).

## What Changes

- **`Containerfile`**:
  - Move `CODEX_VERSION` from `0.169.0` to `0.173.0`.
  - Move `OPENSPEC_VERSION` from `2.0.0` to `2.3.0`.
  - Keep the `node:22-bookworm-slim` base image digest unchanged (`sha256:4b150b48...`, Node `22.23.4`, which satisfies OpenSpec's `>= 22.20.0` requirement).
- **`agent/policies/default.json`**:
  - Update `tested.cli` to `0.173.0` with the new inventory and documentation-MCP measurement dates.
  - Keep policy revision `openai-2026-11-11-v1` unless the static endpoint inventory identifies a new required host.
- **Tests:**
  - `tests/test_image_pins.py`: update the diverging-CLI mutation (`0.173.0` -> `0.173.1`) and the OpenSpec version-range mutation (`2.3.0` -> `^2.3.0`).
  - `tests/test_network_runtime.py`: update the `codex-cli` version assertion and the Bubblewrap/Netlink measurement comment.
  - `tests/test_setup_runtime.py`: update both `codex-cli` version assertions.
- **Documentation:**
  - `docs/network-contract.md`: update the measurement note to name `0.173.0`.
  - `docs/validation.md`: add a dated maintenance entry recording the npm timestamp verification, endpoint inventory diff, `--strict-config` key validation, MCP check, and suite results.
- **Revalidation:** repeat the static inventory of `0.173.0` for `openai-account`, `openai-api`, and `openai-api-docs`, re-verify `--no-daemon`, `--yolo`, and all 10 protected `-c` overrides with `codex exec --strict-config`, re-verify the `openaiDeveloperDocs` MCP server, and re-confirm the Bubblewrap/Netlink sandbox behavior under the guard.
- **Notable upstream behavior notes (no wrapper change in this pure pin bump):**
  - OpenSpec `2.1.0`+ changes the default of `openspec init` to global scope (`~/.agents/skills/`). In `hull-jade` shared-state mode, `/hull-home` is an ephemeral tmpfs (only `.codex` persists), so operators running `openspec init` inside a container must pass `--scope project` and decline migrating local skills to global scope during `openspec update`. OpenSpec `2.1.1`+ bundles skills in the npm package for offline installation; `2.2.0` adds the `$openspec` skill router while keeping explicit `$openspec-*` skills compatible; `2.3.0` adds opt-in Lifecycle Actions.
  - Codex `0.173.0` introduces `features.daemon_updates = false` and removes older GPT-5.6 Sol/Terra model variants (mapping legacy threads forward). Adding `-c features.daemon_updates=false` is intentionally left out of this pure pin bump because restricted sessions already run with `--no-daemon`.
  - Codex `0.171.0`–`0.173.0` enables the TUI workspace view by default, shares MCP connections across threads, starts optional stdio MCP servers lazily, and adds blocking tool hooks (`onFailure = "block"`).

No shared launcher file, `agent/launcher.sh`, or base image digest changes, and no new `hull-ref-*` tag is created.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None expected. Existing `runtime-image` requirements already mandate exact recorded pins matching `tested.cli`, and `network-egress` profiles remain unchanged unless the `0.173.0` inventory finds a new required host. If a new required host appears, implementation stops so a `network-egress` delta can be added before continuing. Until then `skip_specs: true` applies.

## Impact

- **Files:** `Containerfile`, `agent/policies/default.json`, `tests/test_image_pins.py`, `tests/test_network_runtime.py`, `tests/test_setup_runtime.py`, `docs/network-contract.md`, `docs/validation.md`.
- **Image identity:** changes `localhost/hull-jade`; operators must rebuild with exact `HULL_JADE_MAINTENANCE=1` and rerun `--hull-setup` (or `--hull-qualify`) on each host.
- **Out of scope:** updating `node:22-bookworm-slim` (e.g., to `22.23.5`), modifying `agent/launcher.sh` (such as adding `-c features.daemon_updates=false`) or `agent/readme-notes.md`, bumping sibling repositories (`hull-core`, `hull-quartz`, `hull-slate`), and refreshing workspace-root `.agents/skills`.
- **Deferred checks:** real-account and real-API-key authenticated verification stays with the operator after implementation.
