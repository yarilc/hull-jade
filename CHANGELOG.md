# Changelog

All notable changes to `hull-jade` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- Pin Codex `0.179.0`, admitted at the 2026-12-20 update check (previously
  `0.173.0`). The provider hosts, the policy revision and the protected
  `-c` overrides are unchanged.

## [1.1.0]

### Added

- Adopt shared reference `hull-ref-15`. Project egress ACLs (`--hull-acl`)
  grant read-only HTTPS access to explicitly approved paths. `hull-fetch`
  uses those grants, and `--hull-netlog` shows the project's session traffic.
- Schema 3 toolchain recipes can declare persistent state. Use
  `--hull-toolchain check <recipe.json>` to validate a recipe offline.

### Changed

- Update the shared runtime base to Node.js 22.24.0, which includes security fixes.
  Rebuild the runtime image under maintenance to use the updated base.
- **OpenSpec migration (breaking).** The runtime image drops the bundled CLI
  and sessions stop mounting the host's `~/.config/openspec`. Register the
  recipe from the [standalone OpenSpec kit](https://github.com/yarilc/openspec-toolchain)
  with `hull-jade --hull-toolchain add <recipe.json>`. Copy the contents of your
  existing configuration manually into `openspec/.config/openspec/` under
  `~/.config/hull-toolchain-state/` on Linux and WSL or under
  `.config/hull/shared/.config/hull-toolchain-state/` in your desktop home on
  macOS and Windows. See [toolchain state](docs/toolchains.md#toolchain-state).
- The [Codex guide](docs/codex.md) covers authenticated setup and persistent state.

### Fixed

- `--hull-netlog --follow` emits the selected session's final complete records
  once, in order, even when retention moves the log between reads.
- Release archives include the guides linked from the README and validate
  local document paths and headings in both `.tar.gz` and `.zip` formats.

## [1.0.0] - 2026-12-07

### Added

- Initial `1.0.0` release of `hull-jade`, the Hardened Unprivileged Landlock Launcher for Codex CLI (`CODEX_VERSION=0.173.0`).
- Enforced `offline`, `mirror`, and `provider` (`openai-account`, `openai-api`) egress confinement with Landlock ABI-3 + additive seccomp guard, multiplexed CONNECT proxy, and local qualification (`--hull-qualify`).
- Guided interactive setup (`--hull-setup`, `--hull-advanced-setup`) across Linux/WSL, Apple Silicon macOS (dedicated `hull` Podman Machine), and Windows (`--hull-install` / `--hull-uninstall`).
- Shared host toolchain library (`--hull-toolchain`), private session container engine (`localhost/hull-jade-engine:latest`) with nested systemd support, dependency mirrors (`--hull-mirror`), resource budgets, and opt-in host CA trust.
- Product version file (`VERSION`) and `--hull-version` across Linux/WSL, macOS, and Windows without starting Podman, WSL, or the Podman Machine.
- Shared GitHub Actions CI (`ci.yml`) and release automation (`release.yml`) adopted from `hull-core` tag `hull-ref-6`.

### Changed

- Pinned base runtime image to `docker.io/library/node:22-bookworm-slim` (Node.js 22.23.5 multi-arch) with OpenSpec CLI `2.3.0`.
