# Proposal

## Why

Codex currently adopts `sandbox-ref-37` (`be37568`). Reference tag `sandbox-ref-38` (`8f5495a`) fixes real-world public Go dependency mirroring (Google's `https://proxy.golang.org/` returns HTTP `404` on `/sumdb/sum.golang.org/supported`, causing `go get` with `GOSUMDB=sum.golang.org` to fail closed, and Go's parent-prefix discovery probes received HTTP `403` under narrow `module_prefixes`), adds four reviewed opt-in public language mirror catalog profiles (`maven-central`, `pypi`, `npm`, `crates-io`), silences missing-profile warnings for uninstalled default-toolchain `registries`, and updates language toolchain catalog recipes, `/toolchains/toolchains.md`, and `--container-toolchain add` output with current dependency mirror guidance. Adopting `sandbox-ref-38` brings these fixes and catalog improvements to `codex-container` while keeping shared components byte-identical to the reference and maintaining shared mirror library compatibility with `sumdb`-enabled Go profiles.

## What Changes

- **Adopt `sandbox-ref-38` shared files via `tools/propagate.py`.** Apply `sandbox-ref-37` -> `sandbox-ref-38` (`8f5495a6a12b4698e106ebdf0103dafed30811a4`) from `sandbox-container`:
  - **Modify 13 shared files:** `network/mirror.py`, `network/mirror_policy.py`, `setup/common.py`, `setup/mirrors.py`, `setup/toolchain-catalog/go.json`, `setup/toolchain-catalog/maven3.9.json`, `setup/toolchain-catalog/node24.json`, `setup/toolchain-catalog/python3.13.json`, `setup/toolchain-catalog/rust.json`, `setup/toolchains.py`, `tests/test_dependency_mirror.py`, `tests/test_mirror_profiles.py`, and `tests/test_toolchains.py`.
  - **Add 4 shared files:** `setup/mirror-catalog/crates-io.json`, `setup/mirror-catalog/maven-central.json`, `setup/mirror-catalog/npm.json`, and `setup/mirror-catalog/pypi.json`.
  - **No removals**; `codex-container.ps1`, `.gitattributes`, `Containerfile`, `.containerignore`, `network/Containerfile`, `network/.containerignore`, and `agent/launcher.sh` are unchanged (`tests/test_network_runtime.py` already copies `setup/mirror-catalog/` recursively).
  - **Update manifest and current-state references:** move `tests/test_reference_copy.py` to `sandbox-ref-38` (`8f5495a6a12b4698e106ebdf0103dafed30811a4`), and rewrite current-state references in `README.md` (3), `AGENTS.md` (1), `docs/setup.md` (2), and `docs/network-contract.md` (3, keeping 12 historical references).
- **Update Codex's documentation, parity row, and validation record.**
  - Update `README.md` (catalog profile list in the Dependency mirror example) and `docs/setup.md` (`Dependency mirror profiles`) to document optional Go `sumdb` origins (including `https://sum.golang.org/`, local HTTP `200` on `/sumdb/sum.golang.org/supported`, UTF-8 `latest` probing, narrow `module_prefixes` strict-ancestor `404` probes, and a sample Go profile), the four opt-in public language mirror catalog profiles (`maven-central`, `pypi`, `npm`, `crates-io`), silent omission of uninstalled default-toolchain `registries`, and refreshing existing catalog toolchains with `codex-container --container-toolchain add <name>`.
  - Update Codex's `Real enforcement` cell in `docs/network-contract.md` with the `sandbox-ref-38` working-session adoption results (preserving the already-aligned `Sandbox (reference)`, `Claude`, `Antigravity`, `OpenCode`, and `Pi` rows verbatim), and append `## Adoption of sandbox-ref-38: 2026-11-30` to `docs/validation.md`.
- **Keep reference-only assets out of `codex-container`.** `tools/mirror-validate.sh`, `tools/mirror-validate.ps1`, `tests/test_mirror_validate.py`, and the `mirror-validation` spec remain in `sandbox-container`.

## Capabilities

### New Capabilities

_(none)_

### Modified Capabilities

- `dependency-mirror`: Add four opt-in public language catalog profiles (`maven-central`, `pypi`, `npm`, `crates-io`), optional verified HTTPS `sumdb` origin on Go upstreams (local HTTP `200` on `/sumdb/sum.golang.org/supported`, verified forwarding and UTF-8 `latest` probing), local HTTP `404` on strict-ancestor `@v/list` and `@latest` Go probes, and silent omission of uninstalled names declared only by toolchain `registries`.
- `toolchain-library`: Add mirror client summary to `/toolchains/toolchains.md`, declare matching `registries` and dependency mirror notes in the five language catalog recipes (`go`, `maven3.9`, `python3.13`, `node24`, `rust`), and print declared `registries` and `notes` to the operator after `--container-toolchain add`.

## Impact

- **Shared files:** 13 modified and 4 added under `network/`, `setup/`, and `tests/`, copied byte-for-byte from `sandbox-container` tag `sandbox-ref-38` (`8f5495a`). Any shared defect pauses adoption for a fix in `sandbox-container`.
- **Codex-specific files:** `tests/test_reference_copy.py`, `README.md`, `AGENTS.md`, `docs/setup.md`, `docs/network-contract.md`, `docs/validation.md`, and `openspec/specs/{dependency-mirror,toolchain-library}/spec.md`. No changes to `Containerfile`, `.containerignore`, `agent/`, `launcher/`, or Codex's per-agent runtime test files are required.
- **Operators:** Updating to `sandbox-ref-38` changes `network/mirror.py`, `network/mirror_policy.py` (embedded in the immutable egress proxy image and digested by qualification), and the installed release's `setup/` files and catalogs. Operators must rerun `codex-container --container-setup` (or `.\codex-container.ps1 --container-install` / `--container-setup` on Windows) with image refresh enabled so the egress proxy image and release rebuild, and may rerun `codex-container --container-toolchain add <name>` to refresh `registries`/`notes` on already-installed language toolchains.
- **Validation boundary:** In-session checks verify manifest identity, alignment, build-context rules, static checks, and non-runtime unit suites across host Python 3.11.2, `localhost/docgen:1.0.0` (Python 3.12.3), and Rocky Linux 9 (`c7307cfbcff9`, Python 3.9.25). Real-engine `tests/run-runtime.sh` (`--shared`, `--setup`, `--setup-runtime`, `--qualification`), `tools/adoption-run.sh`, and live `tools/mirror-validate.{sh,ps1}` (including live `go get` with `GOSUMDB=sum.golang.org` and `provider` + `/mirror/` coexistence) run as post-closure follow-up on WSL, Rocky Linux 9, and Windows hosts.
