# Design

## Context

See `proposal.md` (Why) for motivation and the 72-hour soak selection.

`agent/readme-notes.md` ("Updating pinned image inputs") and the `runtime-image` spec govern updates in `hull-jade`: changing `CODEX_VERSION` requires re-measuring the OpenAI host inventory, updating `tested.cli` in `agent/policies/default.json` in the same change, rebuilding explicitly with `HULL_JADE_MAINTENANCE=1`, rerunning credential-free and runtime suites, and requalifying.

The policy (`openai-2026-11-11-v1`) records three measurements from `0.169.0` (2026-11-18):
- static URL inventory of the Linux binaries (`auth.openai.com`, `chatgpt.com`, `developers.openai.com`, `api.openai.com`);
- `openaiDeveloperDocs` documentation MCP (`https://developers.openai.com/mcp`);
- inner sandbox behavior under the guard (Bubblewrap requires a Netlink socket denied by the guard, so `agent/launcher.sh` injects `--no-daemon -c sandbox_mode="danger-full-access"` in restricted modes).

In `provider` mode, `agent/launcher.sh` also prepends 10 `-c` overrides (`check_for_update_on_startup`, `analytics.enabled`, `feedback.enabled`, `otel.exporter`, `otel.trace_exporter`, `otel.metrics_exporter`, `features.apps`, `features.plugins`, `features.remote_plugin`, `features.plugin_discovery_prefetch`).

Because this change was planned inside a restricted session without direct npm registry access, the initial version list came from web search rather than `npm view`.

## Goals / Non-Goals

**Goals:**
- Verify exact UTC npm publish timestamps for `@openai/codex` and `@fission-ai/openspec` on a host with registry access before mutating any pin.
- Pin Codex CLI `0.173.0` (`codex-cli 0.173.0`) and OpenSpec `2.3.0` while keeping the `node:22-bookworm-slim` base digest unchanged.
- Re-run the static endpoint inventory and `openaiDeveloperDocs` MCP check on `0.173.0`, comparing host by host against `0.169.0`.
- Re-confirm all launcher-dependent controls: `--no-daemon`, `-c sandbox_mode="danger-full-access"`, `--yolo`, all 10 optional-traffic `-c` overrides under `codex exec --strict-config`, and Bubblewrap/Netlink behavior under the guard.
- Confirm offline OpenSpec `2.3.0` behavior inside the rebuilt image using `--scope project` so skills stay out of the ephemeral `/hull-home` tmpfs.

**Non-Goals:**
- Updating `node:22-bookworm-slim` (including `22.23.5` or aligning the multi-platform index digest from `hull-core`).
- Modifying `agent/launcher.sh` (including adding `-c features.daemon_updates=false`), `agent/readme-notes.md`, or any shared file tracked by `tests/test_reference_copy.py`.
- Adopting new Codex `0.170.0`–`0.173.0` opt-in features (realtime voice WebRTC, remote headless `codex exec --remote`, Amazon Bedrock onboarding, blocking hook configs).
- Running real-account or real-API-key checks (deferred to the operator).

## Decisions

- **Host-side registry gate before editing pins.**
  - *Choice:* Check `npm view ... time --json` against the 72-hour cutoff before modifying `Containerfile`.
  - *Rationale:* Confirms exact UTC publish times from the authoritative registry rather than web summaries. If a different version matches the 72-hour rule, pause and confirm with the user before changing targets.
  - *Alternative rejected:* Trusting web-search dates directly.
- **Keep `agent/launcher.sh` unchanged (defer `features.daemon_updates=false`).**
  - *Choice:* Do not add `-c features.daemon_updates=false` (introduced in Codex `0.173.0`) in this change.
  - *Rationale:* Keeps this change a pure pin bump; restricted sessions already pass `--no-daemon` so no background app-server daemon runs. Still record in `docs/validation.md` whether `0.173.0` accepts the flag under `--strict-config` in case a future hardening change adopts it.
  - *Alternative rejected:* Adding the new `-c` override immediately (would expand wrapper behavior and synthetic argument tests beyond a pure pin bump).
- **Validate every existing `-c` override with `--strict-config`.**
  - *Choice:* Load all 10 provider `-c` keys into a disposable `config.toml` and run `codex exec --strict-config` (plus an invalid-key negative check).
  - *Rationale:* Four minor releases (`0.170.0`–`0.173.0`) can deprecate or rename `[features]` flags (such as `features.remote_plugin` or `features.plugin_discovery_prefetch`). If Codex rejects any key, stop immediately and raise it with the user rather than silently dropping a control.
- **Reuse the 0.169.0 inventory, MCP, and untrusted-workspace measurement methods.**
  - *Choice:* Static URL scan of the `0.173.0` Linux binaries, dummy-key provider run under the logging proxy, and `codex mcp add openaiDeveloperDocs` check from an untrusted directory in both default and `codex exec` modes.
  - *Rationale:* Keeps measurements directly comparable across releases without needing real credentials.
- **Spec delta only on required-host changes.**
  - *Choice:* Retain `skip_specs: true` and revision `openai-2026-11-11-v1` while required hosts remain unchanged. If a new required host appears, pause implementation and add a `network-egress` delta with a new revision (`openai-2026-12-06-v1`).
- **OpenSpec `2.3.0` tested with project scope only.**
  - *Choice:* Run the offline OpenSpec round trip with project-local scope rather than global `~/.agents/skills/`.
  - *Rationale:* In shared-state mode `/hull-home` is an ephemeral tmpfs (`agent/profile.json` persists only `.codex`).

## Risks / Trade-offs

- [Codex `0.173.0` rejects or renames one of the 10 `-c` keys or `--no-daemon`] -> Caught immediately by task 3.2 (`--strict-config` and `--help` checks); stops the change for a user decision rather than weakening optional-traffic suppression.
- [A new required host appears at startup (e.g., plugin sync, shared MCP, WebRTC, or Cloud)] -> Caught by the static scan and dummy-key logging-proxy run; the guard denies unallowlisted hosts, and required additions trigger a `network-egress` delta.
- [Inner sandbox behavior under the guard changes] -> `tests/test_network_runtime.py` exercises the Bubblewrap/Netlink path and classifies any delta via the old-test gate.
- [Known upstream fixes landed in `0.174.0` (e.g., inner-sandbox symlink checks, `codex exec` permission inheritance, stream recovery)] -> Accepted trade-off for enforcing the 72-hour soak rule on 2026-12-06; inside restricted `hull-jade` sessions the outer container and guard remain the enforced boundary. A follow-up bump can adopt `0.174.0` once it ages past 72 hours.
- [Removal of legacy GPT-5.6 Sol/Terra defaults in `0.173.0`] -> Codex maps legacy threads forward upstream; record the upstream note in `docs/validation.md`.
- [Users run `openspec init` without `--scope project` in shared-state mode] -> Skills written to `/hull-home/.agents/skills/` disappear on container exit; recorded in `docs/validation.md` (`agent/readme-notes.md` stays untouched in this pure bump).

## Migration Plan

1. Verify npm timestamps on the host and run the baseline pin/unit tests.
2. Apply the pin, policy metadata, and test updates; rebuild `localhost/hull-jade` with `HULL_JADE_NETWORK=unrestricted HULL_JADE_MAINTENANCE=1 ./hull-jade.sh --hull-build`.
3. Run `--strict-config` control checks, static inventory, MCP untrusted-workspace check, dummy-key logging-proxy run, offline OpenSpec round trip, and credential-free/runtime suites; update `docs/network-contract.md` and `docs/validation.md`.
4. Commit and push `main`, then rerun `--hull-setup` (or `--hull-qualify`) on each host.
5. **Rollback:** tag the prior image before rebuilding (`localhost/hull-jade:previous`) or revert `Containerfile`, `agent/policies/default.json`, and test literals, then rebuild and rerun `--hull-setup`.
