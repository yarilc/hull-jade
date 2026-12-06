# Tasks

## 1. Registry gate and baseline

- [x] 1.1 On a host with direct npm access, run `npm view @openai/codex time --json | jq 'del(.created,.modified) | to_entries | sort_by(.value) | .[-6:]'` and `npm view @fission-ai/openspec time --json | jq 'del(.created,.modified) | to_entries | sort_by(.value) | .[-6:]'`. Confirm `0.173.0` and `2.3.0` are exact published non-prerelease versions at least 72 hours old (and verify `0.174.0` is still below the cutoff); pause and confirm with the user if the eligible target differs.
- [x] 1.2 Record the current `localhost/hull-jade:latest` image ID and reported `codex --version` (`codex-cli 0.169.0`) and `openspec --version` (`2.0.0`), tag the existing image as `localhost/hull-jade:previous` for rollback, and run `python3 -m unittest tests.test_image_pins` plus the credential-free unit suite on the unchanged tree to capture the baseline output.

## 2. Pins, policy, and pin tests

- [x] 2.1 Set `ARG CODEX_VERSION=0.173.0` and `ARG OPENSPEC_VERSION=2.3.0` in `Containerfile` (leaving the `node:22-bookworm-slim` base digest unchanged), update `tested.cli` in `agent/policies/default.json` to `0.173.0` with the new measurement date (keeping revision `openai-2026-11-11-v1` pending task 3.3), and update version literals in `tests/test_image_pins.py` (diverging-CLI mutation `0.173.0` -> `0.173.1`, OpenSpec range `2.3.0` -> `^2.3.0`), `tests/test_network_runtime.py` (`codex-cli 0.173.0` assertion and Bubblewrap/Netlink comment), and `tests/test_setup_runtime.py` (both `codex-cli 0.173.0` assertions). Verify by running `python3 -m unittest tests.test_image_pins` and confirming all tests pass with mutations rejected.
- [x] 2.2 Run `git grep -nE '0\.169\.0|OPENSPEC_VERSION' -- ':!docs/validation.md' ':!openspec/changes/archive'` and verify no active pin or runtime assertion still expects `0.169.0` or `2.0.0` (historical prose excluded).

## 3. Build, controls, endpoint inventory, and MCP measurement

- [x] 3.1 Rebuild with `HULL_JADE_NETWORK=unrestricted HULL_JADE_MAINTENANCE=1 ./hull-jade.sh --hull-build` (adding `HULL_JADE_TRUST_HOST_CA=1` if on a TLS-intercepting network). Verify `codex --version` reports `codex-cli 0.173.0` and `openspec --version` reports `2.3.0` inside the rebuilt image, and record the new image ID.
- [x] 3.2 Re-verify the controls `agent/launcher.sh` relies on inside the rebuilt image (without editing `agent/launcher.sh`): confirm `--no-daemon`, `-c sandbox_mode="danger-full-access"`, and `--yolo` are accepted; load all 10 provider `-c` keys (`check_for_update_on_startup`, `analytics.enabled`, `feedback.enabled`, `otel.exporter`, `otel.trace_exporter`, `otel.metrics_exporter`, `features.apps`, `features.plugins`, `features.remote_plugin`, `features.plugin_discovery_prefetch`) with `codex exec --strict-config` (plus an invalid-key negative check) and record whether `features.daemon_updates=false` is also accepted; confirm Bubblewrap/Netlink behavior under the guard. Stop and report to the user if any existing control is rejected.
- [x] 3.3 Repeat the static URL endpoint inventory of the `0.173.0` Linux binaries using the `0.169.0` method and compare host by host against `agent/policies/default.json`. Verify no new required host appeared for `openai-account`, `openai-api`, or `openai-api-docs`; if one did, stop and agree with the user on a `network-egress` delta and new policy revision (`openai-2026-12-06-v1`).
- [x] 3.4 Re-verify the `openaiDeveloperDocs` MCP server under `openai-api-docs` with a dummy key, and confirm that user-level `codex mcp add openaiDeveloperDocs --url https://developers.openai.com/mcp` still loads from an untrusted workspace in both default mode and `codex exec`. Stop and report to the user if behavior regressed.
- [x] 3.5 Run a dummy-key `provider` session under the logging proxy and verify in the diagnostics/logs that every attempted destination outside the profile is denied by the guard (`policy-denied`). Record all observed hosts.
- [x] 3.6 Update the measured-version note in `docs/network-contract.md` to reference Codex `0.173.0` and the new measurement date, and verify the profile table matches `agent/policies/default.json`.

## 4. Integration suites, OpenSpec check, and validation record

- [x] 4.1 Run the offline OpenSpec `2.3.0` round trip in `--hull-shell` under the guard using project-local scope (temporary directory: `openspec init --scope project --tools none`, `new change`, `validate --all`, `list --json`) and verify it exits 0 without writing skills to `/hull-home/.agents/skills/` and without network access.
- [x] 4.2 Run the credential-free unit suites and `bash tests/run-runtime.sh` across all applicable modes (`--shared`, `--setup`, `--setup-runtime`, `--qualification`, `--wrapper`, `--guard`, `--network-policy`, `--network`, and default). Verify every test passes (or matches documented baseline environment skips under the old-test gate).
- [x] 4.3 Run `bash ../hull-core/tools/shellcheck.sh .` (if pinned image is available; otherwise `bash -n`), `python3 -I ../hull-core/tools/legacy-names.py .`, and `git diff --check`. Verify zero new findings.
- [x] 4.4 Add a dated entry to `docs/validation.md` documenting the 72-hour rule and npm UTC timestamps, old/new image IDs, unchanged base digest, `--strict-config` results (including observation of `features.daemon_updates`), inventory diff, MCP and untrusted-workspace results, dummy-key run, suite results, the OpenSpec `2.1+` `--scope project` caveat in shared-state mode, and the upstream removal of legacy GPT-5.6 Sol/Terra model variants. Verify completeness against `agent/readme-notes.md` ("Updating pinned image inputs").
- [x] 4.5 Run `openspec validate pin-codex-0-173-0 --strict` and verify exit 0 with zero errors before committing on `main`.

## Workflow follow-up

- Push `main` and rerun `--hull-setup` (or `--hull-qualify` for manual protected installations) on each host because the runtime image identity changed.
- Run deferred authenticated operator checks (ChatGPT device-code login, request, token refresh, and real `OPENAI_API_KEY`).
- Archive the change with `/openspec-archive-change` for `pin-codex-0-173-0` (sync specs only if a `network-egress` delta was added).
- Consider adopting Codex `0.174.0` (and evaluating `-c features.daemon_updates=false`) in a separate follow-up change once `0.174.0` passes the 72-hour rule.
