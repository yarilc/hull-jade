# Proposal

## Why

`hull-core` released the shared components as `hull-ref-13` (commit `48971b7`).
This Codex wrapper adopts that tag with `tools/propagate.py` on the
`adopt-hull-ref-13` branch. Eight reference changes fall in the range. Four of
them change capabilities this wrapper declares; the other four only align
documentation, prepare the release record or trim long README notes.

Two migrations are owned by the wrapper and must ship with the shared code.
OpenSpec is no longer an image input: the `openspec` CLI comes from the
operator-managed toolchain library, and tests must assert its absence instead
of a pinned version. The `agent_help` hook is no longer a hook: its exact text
becomes the static `agent/help.txt` that the renderer prints in every entry's
help.

## What Changes

- Adopt `hull-ref-13` from `hull-core`: the shared `network/`, `setup/`,
  `launcher/` and shared tests, the `tests/test_reference_copy.py` manifest and
  current-state references, and the rendered README, guides and help files.
- **BREAKING** Remove OpenSpec from this wrapper's image: drop
  `ARG OPENSPEC_VERSION`, the npm install of `@fission-ai/openspec` and the
  `openspec --version` build check from `Containerfile`; keep the pinned base,
  the Debian HTTPS bootstrap and the pinned Codex CLI install (which still uses
  the optional `build-ca` secret through `NODE_EXTRA_CA_CERTS`). Update
  `tests/test_image_pins.py` and `tests/test_runtime.py` to assert that
  `openspec` is absent. This wrapper has no `tests/image-smoke.sh`; its image
  assertions live in `test_image_pins.py`. Update the Codex notes and pinned
  input procedure to point at the OpenSpec toolchain instead.
- Move the `agent_help` text verbatim to `agent/help.txt` (LF, ASCII), delete
  the hook from `agent/launcher.sh` and render `help/` again. The shared
  alignment check then rejects a leftover hook.
- Take the applicable deltas from `add-project-egress-acls` (project ACL web
  routes on the read-only mirror), `expand-hull-help` (management-command help
  on macOS and Windows, bare `--help` reaching the session, static agent help),
  `move-openspec-to-toolchain` (the image installs no OpenSpec, schema 3
  recipes and `check`), `use-notmpcopyup-for-ephemeral-home` and
  `use-powershell-toolchain-and-fix-pssa` (offline PowerShell image selection).
  `align-openspec-toolchain-docs`, `prepare-hull-ref-13` and
  `trim-wrapper-readme-notes` need no local delta because they change no
  capability this wrapper declares.
- Record the session checklist, its reference evidence and the environment's
  unavailable runner modes in `docs/validation.md`; keep the follow-up checks
  for WSL/native Linux, Apple Silicon and Windows PowerShell 5.1 pending.

## Capabilities

### New Capabilities

None. The reference's `toolchain-state`, `project-egress-acl`,
`egress-traffic-log` and `wrapper-help` capabilities are not declared by this
wrapper; their behavior is not claimed here.

### Modified Capabilities

- `container-isolation`: no capability added to run an optional tool; an
  ephemeral home starts empty with `notmpcopyup`.
- `dependency-mirror`: project ACL `web` routes use the same read-only rules.
- `macos-launcher`: management-command help and bare `--help` forwarding.
- `runtime-image`: the image pins Codex only and installs no OpenSpec CLI.
- `shared-launcher`: bounded hooks with static agent help, and offline
  PowerShell image selection.
- `toolchain-library`: schema 3 recipes with state and the `check` command.
- `windows-launcher`: management-command help without starting a machine.

## Impact

The shared files are byte-identical to the tag. Wrapper-owned changes touch
`Containerfile`, `agent/help.txt`, `agent/launcher.sh`, `agent/readme-notes.md`,
`docs/codex.md`, `tests/test_image_pins.py`, `tests/test_runtime.py`, rendered
docs and help, this change's specs, and `docs/validation.md`. Operators who
use OpenSpec register the `openspec-toolchain` recipe; no configuration is
migrated automatically. Images rebuild under exact maintenance authorization.
