## Codex Notes

### Running Codex

Arguments the wrapper does not own are forwarded to `codex` unchanged, so
`hull-jade exec --full-auto` and `hull-jade resume --last` keep
their meaning. `hull-jade --hull-shell -c 'make test'` runs Bash
instead of Codex. A shell alias can stand in for the CLI:
`alias codex=hull-jade`. The image no longer installs OpenSpec; add the
[OpenSpec toolchain](docs/toolchains.md#standalone-toolchain-repositories) to use
its `openspec` command in a session, run `openspec init` once per workspace and
invoke the project's OpenSpec skills from Codex as `$openspec-*`.

More details are in [docs/codex.md](docs/codex.md):

- [Provider profiles and Codex's own traffic](docs/codex.md#provider-profiles-and-codexs-own-traffic)
- [Codex's own sandbox](docs/codex.md#codexs-own-sandbox)
- [Approval bypass](docs/codex.md#approval-bypass)
- [Codex state](docs/codex.md#codex-state)
- [Toolchains and Codex](docs/codex.md#toolchains-and-codex)
- [Image](docs/codex.md#image)
- [Updating pinned image inputs](docs/codex.md#updating-pinned-image-inputs)
