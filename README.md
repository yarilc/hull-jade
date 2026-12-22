<!-- Generated from hull-core docs/templates/README.md.tmpl. Put wrapper-specific notes in agent/readme-notes.md. -->
# hull-jade

*Hardened Unprivileged Landlock Launcher for Codex CLI.*

> `hull-jade` is an independent project and is not affiliated with or endorsed by OpenAI, Inc. or its affiliates. Codex CLI is named only to identify the software this launcher runs.

`hull-jade` runs `codex` (Codex CLI) inside a read-only, rootless Podman container with restricted networking (Landlock + seccomp), local qualification, resource budgets, a shared host toolchain library, optional dependency mirroring, and a private container engine for container-based tests.

## Quick Start

Download and verify the latest release archive (`SHA256SUMS`) from GitHub Releases—or clone this repository—**outside** your project directories, then follow your platform below. Managed restricted launches qualify automatically when needed, so the first launch after a reboot can take longer.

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

Install Podman via **Homebrew** rather than the desktop/app installer and ensure `~/.local/bin` is on your `PATH`. Stop `podman-machine-default` if it is running; `--hull-setup` automatically initializes and manages a dedicated rootless `hull` Podman Machine (4 CPUs, 8 GiB memory, 100 GiB disk, `/Users` and `/Volumes` mounted) and persists wrapper state, shared directories, toolchain state, mirror profiles, preferences, and toolchain recipes on the Mac under `~/.config/hull/` (see [docs/macos.md](docs/macos.md)):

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

Prerequisites: `podman.exe` (Podman 6.0+ recommended for host CA import), WSL, and PowerShell script execution enabled (`RemoteSigned`). Stop `podman-machine-default` if it is running; `--hull-install` initializes and manages the shared dedicated `hull` Podman Machine automatically and persists wrapper state, shared directories, toolchain state, mirror profiles, preferences, and toolchain recipes on Windows under `%USERPROFILE%\.config\hull\` with user-only NTFS permissions (see [docs/windows.md](docs/windows.md)):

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
| Grant this project read-only web access | `hull-jade --hull-acl add <rule>` / `list` / `remove <id>` |
| Show the session traffic log | `hull-jade --hull-netlog [--follow] [--session <n>] [--json]` |
| Inspect or prune guest cache and scratch | `hull-jade --hull-cache list` / `prune <targets...>` |
| Run basic setup or refresh after an update | `hull-jade --hull-setup` (Windows: `.\hull-jade.ps1 --hull-install`) |
| Choose networking, paths and other setup options | `hull-jade --hull-advanced-setup` |
| Show the installed product version | `hull-jade --hull-version` |
| Show all options and environment variables | `hull-jade --hull-help` |
| Show the subcommands of a management command | `hull-jade --hull-toolchain help` (also `--hull-mirror`, `--hull-acl`, `--hull-netlog`, `--hull-cache`) |

The runtime image no longer includes the OpenSpec CLI, and sessions no longer share the host's `~/.config/openspec`. To keep using OpenSpec, add the OpenSpec toolchain from the [`openspec-toolchain`](docs/toolchains.md#standalone-toolchain-repositories) kit; its configuration then persists as [toolchain state](docs/toolchains.md#toolchain-state). Copy an existing configuration by hand if you want it, into `<area>/openspec/.config/openspec/` as described by the host layout in [toolchain state](docs/toolchains.md#toolchain-state): for example `~/.config/hull-toolchain-state/openspec/.config/openspec/` on native Linux, below `${HOME}/.config/hull/shared/.config/hull-toolchain-state` on macOS and Windows Podman Machine hosts.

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

Remote inference sends prompts and selected context to the configured provider. Offline and mirror modes cannot reach a hosted model. See the [network contract](docs/network-contract.md#remote-inference-and-data-confidentiality).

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

## Guides

| Guide | What it covers |
| --- | --- |
| [Linux & WSL](docs/linux.md) | Rootless Podman prerequisites, `podman.socket` (with/without systemd), direct launches, troubleshooting |
| [macOS (Apple Silicon)](docs/macos.md) | Homebrew Podman, dedicated `hull` machine & auto start/stop, managed Mac command, verification |
| [Windows (PowerShell)](docs/windows.md) | Dedicated `hull` WSL machine & auto start/stop, `--hull-install` / uninstall, Host CA, toolchains, limits |
| [Toolchains & Container Tests](docs/toolchains.md) | Shared `/toolchains` library, the 10 standalone toolchain kits (OpenSpec included), custom recipes and `check`, persistent toolchain state, session container engine & nested systemd |
| [Dependency Mirrors & Host CA](docs/mirrors.md) | `--hull-mirror` profiles, `.hull-mirrors.json`, LAN/public registries, project ACLs and tunnel grants (`--hull-acl`, `hull-fetch`), traffic log and denied destinations (`--hull-netlog`), corporate TLS proxy CA trust |
| [Security, Mounts & Budgets](docs/security.md) | Workspace & Git worktree mounts, shared vs isolated state, capability drop, memory/CPU/process budgets, SELinux/AppArmor |

**Contracts & maintainers:** [Setup reference](docs/setup.md) · [Network contract](docs/network-contract.md) · [Validation record](docs/validation.md)

Shared components and user guides adopted from `hull-core` `hull-ref-21`.
