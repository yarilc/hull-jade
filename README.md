<!-- Generated from hull-core docs/templates/README.md.tmpl. Put wrapper-specific notes in agent/readme-notes.md. -->
# hull-jade

*Hardened Unprivileged Landlock Launcher for Codex CLI.*

> `hull-jade` is an independent project and is not affiliated with or endorsed by OpenAI, Inc. or its affiliates. Codex CLI is named only to identify the software this launcher runs.

`hull-jade` runs `codex` (Codex CLI) inside a read-only, rootless Podman container with restricted networking (Landlock + seccomp), local qualification, resource budgets, a shared host toolchain library, optional dependency mirroring, and a private container engine for container-based tests.

## Quick Start

Clone this repository **outside** your project directories, then follow your platform below. Managed restricted launches qualify automatically when needed, so the first launch after a reboot can take longer.

### Linux / WSL

Prerequisites: rootless Podman, Python 3.9+, Bash, and GNU coreutils (see [docs/linux.md](docs/linux.md)).

```bash
# Make sure ~/.local/bin is on PATH (add this line to ~/.bashrc or ~/.zshrc)
export PATH="$HOME/.local/bin:$PATH"

# Run guided setup once from the checkout
cd /path/to/hull-jade
./hull-jade.sh --hull-setup

# Start a session from any project directory
cd /path/to/my-project
hull-jade
```

### macOS (Apple Silicon)

Install Podman via **Homebrew** rather than the desktop/app installer and ensure `~/.local/bin` is on your `PATH`. Stop `podman-machine-default` if it is running; `--hull-setup` automatically initializes and manages a dedicated rootless `hull` Podman Machine (4 CPUs, 8 GiB memory, 100 GiB disk, `/Users` and `/Volumes` mounted) and persists wrapper state, shared directories, mirror profiles, preferences, and toolchain recipes on the Mac under `~/.config/hull/` (see [docs/macos.md](docs/macos.md)):

```bash
brew update && brew install podman

# Add ~/.local/bin to ~/.zshrc (open a new terminal or export it now)
export PATH="$HOME/.local/bin:$PATH"

# Run guided setup once from a shared checkout on the Mac
cd /path/to/hull-jade
./hull-jade.sh --hull-setup

# Start a session from any shared project directory (starts/stops the machine automatically)
cd /path/to/my-project
hull-jade
```

Both setup modes ask for the Podman Machine's CPU count and memory. To change
either value on an existing machine, follow setup's manual removal guidance
and rerun setup. Removing the machine deletes its guest-resident data.

### Windows (PowerShell 5.1 / 7)

Prerequisites: `podman.exe` (Podman 6.0+ recommended for host CA import), WSL, and PowerShell script execution enabled (`RemoteSigned`). Stop `podman-machine-default` if it is running; `--hull-install` initializes and manages the shared dedicated `hull` Podman Machine automatically and persists wrapper state, shared directories, mirror profiles, preferences, and toolchain recipes on Windows under `%USERPROFILE%\.config\hull\` with user-only NTFS permissions (see [docs/windows.md](docs/windows.md)):

```powershell
# Install the managed command into %LOCALAPPDATA%\Programs\hull-jade and run setup
cd C:\Work\hull-jade
.\hull-jade.ps1 --hull-install

# Open a new PowerShell window, then start a session from any project folder
cd C:\Work\my-project
hull-jade
```

## Everyday Usage

| Task | Command |
| --- | --- |
| Start an interactive session in the current project | `hull-jade` |
| Run a command in the container shell | `hull-jade --hull-shell -c 'git status'` |
| Work inside a Git worktree (mounts parent directory) | `hull-jade --hull-git-worktree` |
| Add or list host toolchains | `hull-jade --hull-toolchain add <recipe.json>` / `list` |
| Add or list dependency mirror profiles | `hull-jade --hull-mirror add <profile.json>` / `list` |
| Run basic setup or refresh after an update | `hull-jade --hull-setup` (Windows: `.\hull-jade.ps1 --hull-install`) |
| Choose networking, paths and other setup options | `hull-jade --hull-advanced-setup` |
| Show all options and environment variables | `hull-jade --hull-help` |

## Network Modes

| `HULL_JADE_NETWORK` | Behavior |
| --- | --- |
| `provider` *(setup default)* | Restricted CONNECT proxy to the selected auth profile hosts + optional `/mirror/` |
| `offline` | No external network (`--network=none` + Landlock/seccomp guard); loopback only |
| `mirror` | Restricted read-only access to operator-approved dependency mirrors without provider access |
| `unrestricted` | Explicit ordinary runtime networking (same capability drop and resource budgets) |

Restricted modes never fall back to `unrestricted` automatically.

### Authentication & allowed provider hosts

| Method | How to authenticate | Allowed hosts |
| --- | --- | --- |
| `account` | `hull-jade login --device-auth` | `auth.openai.com`, `chatgpt.com`, `developers.openai.com` |
| `api` | export `OPENAI_API_KEY` (Windows: `$env:OPENAI_API_KEY`) | `api.openai.com` |

> **Provider mode limit (residual exfiltration):** destination and TLS SNI binding cannot distinguish your credentials from attacker-supplied ones, so any allowed host listed above can receive workspace data sent with a foreign API key or account. Neither this disclosure nor reducing allowed hosts removes that channel; only `offline` mode starts without any external channel.

## Codex Notes

### Running Codex

Arguments the wrapper does not own are forwarded to `codex` unchanged, so
`hull-jade exec --full-auto` and `hull-jade resume --last` keep
their meaning. `hull-jade --hull-shell -c 'make test'` runs Bash
instead of Codex. A shell alias can stand in for the CLI:
`alias codex=hull-jade`. OpenSpec is installed in the image: run
`openspec init` once per workspace from `--hull-shell`, then invoke the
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
  sessions get no key unless `HULL_JADE_ENV_VARS` lists it in
  unrestricted mode. No key is copied into the image or the policy.
- `developers.openai.com` serves the OpenAI documentation MCP server
  (`codex mcp add openaiDeveloperDocs --url https://developers.openai.com/mcp`).
  `openai-account` includes it. For the API key, setup proposes `openai-api`.
  To opt into the extension, set `HULL_JADE_NETWORK_PROFILE=openai-api-docs`.
  Managed launches qualify the selected profile as needed. For a manually
  prepared installation, run `--hull-qualify` with the same profile first.
- With `openai-api-docs`, both `api.openai.com` and `developers.openai.com`
  can receive workspace data sent with a foreign API key, as the residual
  exfiltration limit above describes.
- ChatGPT browser sign-in needs a callback on `localhost:1455` that the host
  browser cannot reach, and no port is published. Use
  `hull-jade login --device-auth`, after enabling device code sign-in in
  the ChatGPT security settings or workspace permissions, or an API key. On
  Windows, basic setup prints pending `hull-jade.ps1 login --device-auth`
  instructions while `--hull-advanced-setup` offers optional device-code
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
sandbox selected that way fails before the command. `--hull-shell` and
`unrestricted` sessions get no override, and Codex's own sandbox keeps working
in `unrestricted`, on Windows too.

### Approval bypass

`HULL_JADE_YOLO=1` adds `--yolo` to that session, disabling Codex's approvals and
its sandbox. It accepts `1/true/yes` and `0/false/no` in any case; empty
means disabled, and any other value, including a word surrounded by spaces,
stops the launch before image operations. Shell mode validates the value but
never adds the flag. Disabling YOLO does not neutralize native flags or saved
settings. Use it only when the container and its mounts are a trusted
environment: `HULL_JADE_NETWORK` still sets the network boundary, which
YOLO and Codex's settings cannot widen.

### Codex state

On macOS and Windows the default shared Codex configuration and credentials
live under `~/.config/hull/hull-jade/config/` on the host. On Windows
`~` is `%USERPROFILE%`. The default isolated home is in `hull-jade/state/`
under the same sandbox root. Setup can recover those paths and its non-secret
preferences after machine recreation. When moving from native Codex or a
legacy guest `~/.codex` to this host-backed state, sign in again.

The isolated home of `HULL_JADE_STATE_DIR` holds its own `.codex`, with
its own configuration, sessions and sign-in: the shared `~/.codex` is neither
mounted nor imported, so sign in again there. Changing `CODEX_HOME` or the
isolated home selects other settings and sessions, and nothing is copied
between them. With `HULL_JADE_READONLY_STATE`, Codex cannot save
sign-ins or sessions.

### Toolchains and Codex

The wrapper never edits `AGENTS.md` or installs skills. To have Codex use the
toolchain library, add one line to the project's `AGENTS.md` or to
`$CODEX_HOME/AGENTS.md`:

```markdown
Read /toolchains/toolchains.md before using or looking for build tools.
```

Recipes cannot set Codex's own variables: `HULL_JADE_*`, `CODEX_HOME`,
`HULL_JADE_YOLO` and every `CODEX_` and `OPENAI_` variable (for example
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
   `HULL_JADE_NETWORK=unrestricted HULL_JADE_MAINTENANCE=1 ./hull-jade.sh --hull-build`.
3. Check `codex --version` and `openspec --version` in the image, then rerun
   `tests/test_image_pins.py` and the adoption checklist's runner modes.
4. Record the tested versions, digest and results with the date in
   `docs/validation.md`.

## Guides

| Guide | What it covers |
| --- | --- |
| [Linux & WSL](docs/linux.md) | Rootless Podman prerequisites, `podman.socket` (with/without systemd), direct launches, troubleshooting |
| [macOS (Apple Silicon)](docs/macos.md) | Homebrew Podman, dedicated `hull` machine & auto start/stop, managed Mac command, verification |
| [Windows (PowerShell)](docs/windows.md) | Dedicated `hull` WSL machine & auto start/stop, `--hull-install` / uninstall, Host CA, toolchains, limits |
| [Toolchains & Container Tests](docs/toolchains.md) | Shared `/toolchains` library, the 9 standalone toolchain kits, custom recipes, session container engine & nested systemd |
| [Dependency Mirrors & Host CA](docs/mirrors.md) | `--hull-mirror` profiles, `.hull-mirrors.json`, LAN/public registries, corporate TLS proxy CA trust |
| [Security, Mounts & Budgets](docs/security.md) | Workspace & Git worktree mounts, shared vs isolated state, capability drop, memory/CPU/process budgets, SELinux/AppArmor |

**Contracts & maintainers:** [Setup reference](docs/setup.md) · [Network contract](docs/network-contract.md) · [Validation record](docs/validation.md)

Shared components and user guides adopted from `hull-core` `hull-ref-1`.
