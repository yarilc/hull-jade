# Design

## Context

`codex-container` tracks `sandbox-container` shared components (`launcher/`, `network/`, `setup/`, and `SHARED_TESTS`) through `tests/test_reference_copy.py` and `tools/propagate.py`. Currently `codex-container` is clean on `main` at `sandbox-ref-37` (`be37568`, with `complete-sandbox-ref-37-alignment` merged and the six-repo parity table already aligned with `Sandbox (reference)` and `Claude` at `sandbox-ref-38`). See `proposal.md` for motivation and scope.

All 17 shared changes between `sandbox-ref-37` and `sandbox-ref-38` (`8f5495a`) are confined to `network/mirror*.py`, `setup/common.py`, `setup/mirrors.py`, `setup/toolchains.py`, `setup/mirror-catalog/*.json`, `setup/toolchain-catalog/*.json`, and three shared test modules (`tests/test_dependency_mirror.py`, `tests/test_mirror_profiles.py`, `tests/test_toolchains.py`). A dry run of `tools/propagate.py ../codex-container sandbox-ref-37 sandbox-ref-38` reports zero `review:` lines and zero `not adopted` files: `tests/test_network_runtime.py` already copies `setup/mirror-catalog/` recursively via `shutil.copytree`, and `Containerfile`, `.containerignore`, `network/Containerfile`, `network/.containerignore`, `agent/launcher.sh`, `codex-container.ps1`, and `.gitattributes` are unchanged.

## Goals / Non-Goals

**Goals:**
- Adopt all 17 shared files byte-for-byte from `sandbox-ref-38` (`8f5495a6a12b4698e106ebdf0103dafed30811a4`) using `tools/propagate.py --apply`.
- Keep Codex's `provider` default, authentication methods (`openai-account`, `openai-api`), `CODEX_YOLO`, `CODEX_CONTAINER_*` variable prefix, `agent_build_args` revision-input hook, and runtime tests intact.
- Align `README.md`, `docs/setup.md`, `docs/network-contract.md`, `docs/validation.md`, and Codex's OpenSpec specs (`dependency-mirror`, `toolchain-library`) with `sandbox-ref-38`.
- Verify every host-runnable unit suite across Python `3.11.2`, `localhost/docgen:1.0.0` (Python `3.12.3`), and Rocky Linux 9 (`c7307cfbcff9`, Python `3.9.25`) in the working session.

**Non-Goals:**
- Modifying any shared file locally in `codex-container` (any shared defect stops adoption for a fix in `sandbox-container`).
- Copying reference-only scripts/specs (`tools/mirror-validate.{sh,ps1}`, `tests/test_mirror_validate.py`, `mirror-validation` spec) into `codex-container`.
- Propagating `sandbox-ref-38` to `antigravity-container`, `opencode-container`, or `pi-container` in this change.

## Decisions

1. **Clean-tree stash around `tools/propagate.py --apply`.**
   - `tools/propagate.py --apply` refuses a dirty working tree and creates branch `adopt-sandbox-ref-38` itself.
   - Decision: keep `main` clean during planning (leaving only the untracked `openspec/changes/adopt-sandbox-ref-38/` directory), then at the start of apply run `git stash push -u -- openspec/changes/adopt-sandbox-ref-38`, invoke `python3 -I tools/propagate.py ../codex-container sandbox-ref-37 sandbox-ref-38 --apply` from `sandbox-container`, and `git stash pop` onto the newly created `adopt-sandbox-ref-38` branch.
   - Alternative rejected: copying files manually onto a hand-created branch — bypasses `propagate.py`'s fork/manifest/document guards.

2. **No per-agent code or build-context edits.**
   - `network/mirror.py` and `network/mirror_policy.py` are already admitted by `network/.containerignore` and copied by `network/Containerfile`; `setup/common.py` `MANIFEST` carries the four new `setup/mirror-catalog/*.json` files automatically; `tests/test_network_runtime.py` copies `setup/mirror-catalog/` via `shutil.copytree`.
   - Decision: leave `Containerfile`, `.containerignore`, `agent/`, `launcher/`, and Codex's per-agent tests untouched, and verify `tests.test_reference_copy`, `tests.test_alignment`, `tests.test_image_pins`, and `tests.test_agent_profile` after `--apply`.

3. **Documentation alignment scoped to Codex's `README.md`, `docs/setup.md`, `docs/network-contract.md`, and `docs/validation.md`.**
   - `propagate.py --apply` rewrites current-state tag mentions in `README.md` (3), `AGENTS.md` (1), `docs/setup.md` (2), and `docs/network-contract.md` (3, keeping 12 historical mentions).
   - Decision: update the catalog comment in `README.md` (`rocky9`, `al2023`, `maven-central`, `pypi`, `npm`, `crates-io`), port the `Dependency mirror profiles` prose updates from `sandbox-container/docs/setup.md` using `codex-container` command names (preserving Codex's note pointing to reference `tools/mirror-validate`), update Codex's `Real enforcement` cell in `docs/network-contract.md` (keeping the already-aligned `Sandbox (reference)`, `Claude`, `Antigravity`, `OpenCode`, and `Pi` rows verbatim), and append `## Adoption of sandbox-ref-38: 2026-11-30` to `docs/validation.md`.

## Risks / Trade-offs

- **Shared mirror library forward-compatibility:** Until `codex-container` adopts `sandbox-ref-38` and operators refresh `--container-setup`, any `go-public` profile using the new `sumdb` field in `~/.local/share/sandbox-mirrors` is rejected by `sandbox-ref-37` `mirror_policy.py`. -> **Mitigation:** Adopt `sandbox-ref-38` and document the required `--container-setup` / `--container-install` refresh with image rebuild.
- **Real-engine suites unavailable offline in the working session:** `localhost/codex-cli:latest`, `localhost/codex-guard-toolchain:development`, and lint images are absent in this guarded session. -> **Mitigation:** Run full non-runtime unit discovery across Python 3.11.2, 3.12.3 (`docgen:1.0.0`), and 3.9.25 (Rocky 9 `c7307cfbcff9`), cite `sandbox-ref-38` reference live Windows Go validation, and schedule `tools/adoption-run.sh` and `tools/mirror-validate.{sh,ps1}` as explicit post-closure follow-up.
- **Stale installed toolchain metadata:** Already-installed language toolchains in `~/.local/share/sandbox-toolchains` keep their old `notes`/`registries` until re-added. -> **Mitigation:** Document `codex-container --container-toolchain add <name>` in `docs/setup.md`.

## Migration Plan

1. Apply `sandbox-ref-37` -> `sandbox-ref-38` via `tools/propagate.py --apply`, update Codex docs/parity/validation, and complete in-session verification.
2. Sync `dependency-mirror` and `toolchain-library` specs, archive `adopt-sandbox-ref-38`, commit on `adopt-sandbox-ref-38`, merge `--no-ff` onto `main`, and copy Codex's updated parity row into `sandbox-container` and the other four sibling wrappers.
3. On each operator host (Windows Podman Machine, WSL, Rocky Linux 9): pull `main` and rerun `.\codex-container.ps1 --container-install` (Windows) or `codex-container --container-setup` (Linux/WSL) with image refresh enabled so the egress proxy image (`network/mirror*.py`) and installed release catalogs update. Rollback uses the retained previous release under `~/.local/lib/codex-container/releases/` with its matching proxy image (removing any `sumdb`-bearing Go profile if rolling back to `sandbox-ref-37`).
