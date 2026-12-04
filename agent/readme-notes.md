## Codex Notes

### Running Codex

Arguments the wrapper does not own are forwarded to `codex` unchanged, so
`codex-container exec --full-auto` and `codex-container resume --last` keep
their meaning. `codex-container --container-shell -c 'make test'` runs Bash
instead of Codex. A shell alias can stand in for the CLI:
`alias codex=codex-container`. OpenSpec is installed in the image: run
`openspec init` once per workspace from `--container-shell`, then invoke the
project's OpenSpec skills from Codex as `$openspec-*`.

### Provider profiles and Codex's own traffic

| Profile | Allowed destinations | Credentials |
| --- | --- | --- |
| `openai-api` | `api.openai.com:443` | `OPENAI_API_KEY` |
| `openai-account` | `auth.openai.com:443`, `chatgpt.com:443`, `developers.openai.com:443` | ChatGPT sign-in stored in `CODEX_HOME` |
| `openai-api-docs` | `api.openai.com:443`, `developers.openai.com:443` | `OPENAI_API_KEY` |

- Offline and mirror sessions cannot reach the OpenAI API. Use `provider`
  for a Codex session that also needs dependencies.
- A host `OPENAI_API_KEY` is forwarded by name only with `openai-api` or
  `openai-api-docs`, never with `openai-account`. Offline and unrestricted
  sessions get no key unless `CODEX_CONTAINER_ENV_VARS` lists it in
  unrestricted mode. No key is copied into the image or the policy.
- `developers.openai.com` serves the OpenAI documentation MCP server
  (`codex mcp add openaiDeveloperDocs --url https://developers.openai.com/mcp`).
  `openai-account` includes it. For the API key, setup proposes `openai-api`.
  To opt into the extension, set `CODEX_CONTAINER_NETWORK_PROFILE=openai-api-docs`.
  Managed launches qualify the selected profile as needed. For a manually
  prepared installation, run `--container-qualify` with the same profile first.
- With `openai-api-docs`, both `api.openai.com` and `developers.openai.com`
  can receive workspace data sent with a foreign API key, as the residual
  exfiltration limit above describes.
- ChatGPT browser sign-in needs a callback on `localhost:1455` that the host
  browser cannot reach, and no port is published. Use
  `codex-container login --device-auth`, after enabling device code sign-in in
  the ChatGPT security settings or workspace permissions, or an API key. On
  Windows, basic setup prints pending `codex-container.ps1 login --device-auth`
  instructions while `--container-advanced-setup` offers optional device-code
  sign-in inside the Podman Machine. It saves credentials in the selected
  wrapper state.
- Provider sessions place `-c` overrides before your arguments that turn off
  the update check, analytics, feedback, OpenTelemetry exporters, apps and
  plugins. A `-c` you pass after them wins. A remote MCP server in
  `config.toml` whose host is not in the profile fails with `HTTP CONNECT
  failed`: disable it under `[mcp_servers.<name>]`, or use a profile that
  allows its host. Changing Codex's writable settings cannot add network
  destinations.

### Codex's own sandbox

Codex's command sandbox cannot run under the guard: its Bubblewrap path needs
a Netlink socket that the guard denies, and its Landlock-only path refuses to
run without Bubblewrap. In `offline`, `mirror` and `provider` the wrapper adds
a protected `--no-daemon -c sandbox_mode="danger-full-access"` before your
arguments, so Codex runs embedded, without its background server, and executes
commands without its inner sandbox. The guard stays the enforced boundary. A
`--sandbox` or `-c sandbox_mode=...` you pass after it wins, and an inner
sandbox selected that way fails before the command. `--container-shell` and
`unrestricted` sessions get no override, and Codex's own sandbox keeps working
in `unrestricted`, on Windows too.

### Approval bypass

`CODEX_YOLO=1` adds `--yolo` to that session, disabling Codex's approvals and
its sandbox. It accepts `1/true/yes` and `0/false/no` in any case; empty
means disabled, and any other value, including a word surrounded by spaces,
stops the launch before image operations. Shell mode validates the value but
never adds the flag. Disabling YOLO does not neutralize native flags or saved
settings. Use it only when the container and its mounts are a trusted
environment: `CODEX_CONTAINER_NETWORK` still sets the network boundary, which
YOLO and Codex's settings cannot widen.

### Codex state

On macOS and Windows the default shared Codex configuration and credentials
live under `~/.config/sandboxes/codex-container/config/` on the host. On Windows
`~` is `%USERPROFILE%`. The default isolated home is in `codex-container/state/`
under the same sandbox root. Setup can recover those paths and its non-secret
preferences after machine recreation. When moving from native Codex or a
legacy guest `~/.codex` to this host-backed state, sign in again.

The isolated home of `CODEX_CONTAINER_STATE_DIR` holds its own `.codex`, with
its own configuration, sessions and sign-in: the shared `~/.codex` is neither
mounted nor imported, so sign in again there. Changing `CODEX_HOME` or the
isolated home selects other settings and sessions, and nothing is copied
between them. With `CODEX_CONTAINER_READONLY_STATE`, Codex cannot save
sign-ins or sessions.

### Toolchains and Codex

The wrapper never edits `AGENTS.md` or installs skills. To have Codex use the
toolchain library, add one line to the project's `AGENTS.md` or to
`$CODEX_HOME/AGENTS.md`:

```markdown
Read /toolchains/toolchains.md before using or looking for build tools.
```

Recipes cannot set Codex's own variables: `CODEX_CONTAINER_*`, `CODEX_HOME`,
`CODEX_YOLO` and every `CODEX_` and `OPENAI_` variable (for example
`OPENAI_BASE_URL`). A toolchain installed by another wrapper that sets one
keeps working here without that variable, with a warning.

### Image

The image pins the `node:22-bookworm-slim` base by digest, Codex CLI by
`CODEX_VERSION` and OpenSpec by `OPENSPEC_VERSION`; `tests/test_image_pins.py`
rejects floating tags, `@latest` and version ranges. Codex cannot update
itself inside a session, because the image root is read-only.

### Updating pinned image inputs

1. Change `CODEX_VERSION`, `OPENSPEC_VERSION` or the base digest in
   `Containerfile`; resolve a new digest with
   `podman pull docker.io/library/node:22-bookworm-slim` and
   `podman image inspect --format '{{.Digest}}'`.
2. Rebuild explicitly with
   `CODEX_CONTAINER_NETWORK=unrestricted CODEX_CONTAINER_MAINTENANCE=1 ./codex-container.sh --container-build`.
3. Check `codex --version` and `openspec --version` in the image, then rerun
   `tests/test_image_pins.py` and the adoption checklist's runner modes.
4. Record the tested versions, digest and results with the date in
   `docs/validation.md`.
