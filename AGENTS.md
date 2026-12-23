# Repository Guidelines

## Family workspace

<!-- family-workspace:start -->
The Hull repositories are developed as sibling checkouts in one workspace:
`hull-core` (the reference), the six wrappers and the ten toolchain kits. The
workspace root is not a Git repository: nothing kept there is versioned or
safe from cleanup.

- Family-wide OpenSpec changes and specs live in `hull-core/openspec/`, even
  when a change touches every wrapper or kit. The root `openspec/` only points
  there.
- Artifacts with historical or shared value that cannot be a spec or change of
  `hull-core` go to `hull-core/openspec/workspace-history/`, through a
  `hull-core` commit.
- Shared agent memory lives in `hull-core/openspec/workspace-history/memory/`.
  Read its `README.md` when a session starts. Record there, through a
  `hull-core` commit, what later sessions need and no repository records.
  Agents keep no harness-private memory. Keep every instruction and note
  for agents in `AGENTS.md` or in the shared memory.
- Pinned upstream inputs (agent CLIs, images, kit components, locked
  packages, GitHub Actions) change only to a release that the update
  admission policy admits: see "Updating pinned upstream inputs" in
  `hull-core/docs/propagation.md`.
- Session scratch (logs, check scripts, test temporary directories, disposable
  clones) goes under `.scratch/<topic>/` in the workspace root, never in a
  repository or in a new directory at the root, and is removed once its
  results are recorded.
- An agent that delegates checks to subagents gives each one a prepared script
  with its own scratch directory and log, and checks every report against its
  log.
- Write documentation in English, and talk with the user in Italian.
- On a pushing clone, explicitly enable the reviewed privacy hooks with
  `python3 -I .github/scripts/privacy.py hooks install`. If hooks are absent
  or use a custom path, run `python3 -I .github/scripts/privacy.py check --ref <ref>`
  for every proposed branch and tag. See `hull-core/docs/propagation.md` for
  activation, updates and manual integration.
- Commit and merge locally; push only when the user asks.
<!-- family-workspace:end -->

## Project Structure & Module Organization

- `hull-jade.sh` is the thin entry script, identical in every wrapper:
  it sources the shared launcher core `launcher/core.sh` with Codex's agent
  part `agent/launcher.sh` (profile values and four hooks: the `HULL_JADE_YOLO`
  help, the `--yolo` approval bypass, the protected Codex arguments and the
  build input `network/revisions.py`, which the core's fixed list omits). The
  core owns argument parsing, mounts, user mapping, Podman checks and the
  session lifecycle; `docs/launcher-contract.md` in `hull-core` is its
  contract.
- `hull-jade.ps1` is the thin Windows entry, identical in every
  wrapper: it runs `launcher/windows/core.ps1`, which uses
  `launcher/windows/machine.ps1` to manage the dedicated `hull` Podman
  Machine and starts the managed installation in its WSL distribution through
  `launcher/windows/bootstrap.sh`, and runs sessions and setup in the machine's
  systemd namespaces through `launcher/windows/enter.sh`. Windows supports
  every network mode that setup prepared; host Podman delegation was removed
  there as on Linux. See `docs/windows.md`.
- The Bash entry dispatches macOS to `launcher/macos/entry.py`. The shared
  `launcher/macos/machine.py` manages the dedicated rootless Apple Silicon
  `hull` Podman Machine. `launcher/macos/guest.py` stages setup inputs
  and enters the protected release under the machine's session lease. After a
  completed setup the entry installs a private copy of the setup inputs in
  `~/.local/lib/hull-jade` on the Mac and the managed command
  `~/.local/bin/hull-jade`, and prints the `~/.zshrc` `PATH` line
  without editing it. The Mac launcher and its installed copy, the command,
  connection state and private guest files must stay outside the effective
  writable project scope. Both desktop entries detach stdin for Podman
  Machine operations, capture host CA trust before boot, and pass the choice
  to guest setup. Configuration and isolated state persist in
  `~/.config/hull/hull-jade/{config,state}` on the host. The host
  sandbox root also holds portable `preferences.json`, shared mirror
  profiles, and toolchain recipes for machine recovery.
- `Containerfile` defines the Codex runtime image and bundled tools.
- `README.md` and `docs/{linux,macos,windows,toolchains,mirrors,security}.md`
  are rendered from `hull-core`'s templates with `agent/profile.json`
  and `agent/readme-notes.md` (`tools/render_docs.py` there, run by
  `tools/propagate.py --apply`). Put Codex-specific text in
  `agent/readme-notes.md`; edits to the rendered files are overwritten at the
  next adoption.
- `openspec/specs/` contains current behavior contracts; `openspec/changes/`
  holds active proposals and dated archives.
- `tests/` contains synthetic wrapper tests and opted-in real Podman checks.
- `docs/validation.md` records verification results and environment limitations.
- `docs/network-contract.md` records the network mode contract, the shared
  reference and the intentional per-agent differences.
- `agent/profile.json` is the single source of Codex-specific values used by
  shared code; `agent/policies/default.json` holds the OpenAI provider profiles.
- `network/` holds the shared restricted-session implementation (guard, proxy,
  relay, policy, platform checks, qualification, the read-only dependency
  mirror `mirror*.py` with the protocol revisions in `revisions.py`, and the
  `session.py` helper); `setup/` holds the shared guided setup (`setup.py`,
  `common.py`, `launch.py`, `smoke.py`), the `diagnostics.py` stderr filter,
  the operator toolchain library (`toolchains.py`, mounted read-only at
  `/toolchains`) and the dependency mirror library (`mirrors.py`); recipes
  and mirror profiles are files the operator passes by path, and no catalog
  is bundled. `docs/setup.md` documents it.

## Shared and agent-specific files

`network/`, `setup/`, `launcher/` and the shared tests listed in
`tests/test_alignment.py` (`sandbox_profile.py`, `test_alignment.py`,
`test_launcher.py`, `fake_podman.py`, `test_setup.py`,
`test_agent_profile.py`, `test_network_policy.py`, `test_mux.py`,
`test_tls_client_hello.py`, `test_tls_proxy.py`, `test_platform.py`,
`test_qualification.py`, `test_guard.py`, `test_session.py`,
`test_network_feasibility.py`, `test_engine.py`, `test_toolchains.py`,
`test_windows_bootstrap.py`, `test_windows_enter.py`, `test_mirror_profiles.py`,
`test_dependency_mirror.py`, `test_macos_launcher.py`, `test_acl.py`, `test_netlog.py`,
`test_cache.py`, `guard_terminal_probe.py` and their fixtures) are copied unchanged from
`hull-core` at tag `hull-ref-22`. Never edit them here and never add an
agent identifier (`codex`, `openai`) to them: fix a defect in `hull-core`
first, then copy the files again and update the manifest in
`tests/test_reference_copy.py`. Codex values come only from `agent/`, the
entry scripts (`hull-jade.sh`, and `hull-jade.ps1`, the same text
in every wrapper under the wrapper's name), `Containerfile`, `.containerignore` and the per-agent tests
(`test_wrapper.py` for Codex's agent part only, `test_setup_wrapper.py`, `test_runtime.py`, `test_network_runtime.py`,
`network_tls_fixture.py`, `test_setup_runtime.py`, `test_image_pins.py`,
`test_reference_copy.py`, `run-runtime.sh`). `tests/test_alignment.py` enforces
the identifier scan and wrapper/profile consistency;
`tests/test_reference_copy.py` enforces byte identity with the tag. The core
calls `network/session.py` (`prepare`, `start`, `agent-args`, `stop`) and never
re-implements the restricted lifecycle inline.

## Build, Test, and Development Commands

Run from the repository root:

```bash
bash ./hull-jade.sh --hull-setup          # Basic guided setup and managed launcher
bash ./hull-jade.sh --hull-advanced-setup # Full setup questionnaire and options
export HULL_JADE_NETWORK=unrestricted   # direct launches: offline/mirror/provider/unrestricted
HULL_JADE_MAINTENANCE=1 ./hull-jade.sh --hull-build  # Build only, then exit
./hull-jade.sh                    # Start in the current workspace
./hull-jade.sh --hull-shell # Open Bash in the runtime image
./hull-jade.sh --hull-help  # Show wrapper options
HULL_JADE_NETWORK=offline ./hull-jade.sh --hull-qualify  # Restricted gate
bash -n hull-jade.sh launcher/core.sh agent/launcher.sh  # Check Bash syntax
git diff --check                       # Check whitespace
openspec validate --specs --strict      # Validate main specifications
bash ../hull-core/tools/shellcheck.sh .   # ShellCheck at warning level
bash ../hull-core/tools/powershell.sh .   # PSScriptAnalyzer and shim tests
```

Every tracked `*.sh` file, the shared `launcher/core.sh` and launcher fixtures
included, passes `tools/shellcheck.sh` of `hull-core` (pinned
ShellCheck, warning level). Codex's agent part `agent/launcher.sh` starts with
`# shellcheck shell=bash disable=SC2034,SC2154`, because the core reads its data
and defines the state its hooks read.

Every tracked `*.ps1` file passes `tools/powershell.sh` of `hull-core`
(pinned PSScriptAnalyzer, warning level), which also runs the shared shim tests
`tests/windows/shim_tests.ps1` against a fake `wsl.exe`. The thin entry and the
shim stay ASCII and run on Windows PowerShell 5.1 and PowerShell 7; Windows
PowerShell 5.1 itself is validated on a Windows host, as follow-up after
closure.

Host Linux rootless Podman is verified before image operations and startup,
independently of YOLO, shell mode, and explicit builds. Local Podman needs no
API service. Explicit absolute same-host Unix `CONTAINER_HOST` launch
connections verify that launch service, which never reaches the session; named,
TCP/SSH, implicit remote, and unverifiable contexts are rejected. All absolute
bind sources must refer to the same host; forwarded cross-host sockets are
unsupported. Host Podman delegation was removed: an exact
`HULL_JADE_PODMAN=1` stops every launch with migration guidance before
any engine query, and `HULL_JADE_PODMAN_SOCKET` is ignored.
Container-based tests use the session container engine instead: a private
rootless engine started with the session when the toolchain library holds image
toolchains (`launcher/engine/`, the `session-container-engine` capability).
Never mount a host Podman socket into a session or into the engine. The Podman
command stays installed as the engine's client; without an engine the session
has no `CONTAINER_HOST`.
Both Codex and shell modes use a read-only image root with writable workspace,
persistent `CODEX_HOME`, and ephemeral `/tmp`, `/var/tmp`, `/run`, and home.
`CODEX_HOME` defaults to the caller's shared `~/.codex` on native Linux and to
the host-backed `hull-jade/config` directory on desktop Podman Machines.
Isolated state is explicit opt-in. Before image
operations, missing state is created privately with a scoped umask, and its
resolved directory must be caller-owned, accessible, and deny group/other
permissions. Reject invalid state without automatic chmod/chown; suggest an
explicit correction or private native Linux storage when Unix modes are ignored.
State checks do not audit ancestors, ACLs, or every existing file.
Use `--hull-git-worktree` from a worktree root to expose its immediate
physical parent while preserving the starting directory.

The launcher behavior (launch engine verification, YOLO parsing, naming, signals,
creation recovery, cleanup, TTY handling, temporary storage, environment and
image freshness) lives in the shared core and is tested once by
`tests/test_launcher.py`; change it in `hull-core`, never here. In
short: a signal starts shutdown at once within one 20-second deadline,
`/tmp`, `/var/tmp` and `/run` are `noexec` tmpfs mounts (128/64/32 MiB), the
shared-state home is a fresh `noexec` per-session directory on native guest
scratch storage, `/hull-cache` holds the per-project guest cache and
`/hull-scratch` the per-session scratch, images carry a `build-inputs-hash`
label and a stale image is refused, and `--hull-build` without Codex arguments
builds and exits. Codex declares no executable temporary storage.

Setup is the first step for new users. An unset or empty
`HULL_JADE_NETWORK` selects `provider`, Codex's default; without a
protected installation or the saved provider settings (profile, policy, runtime
directory, proxy image) the launch stops with `setup required:` guidance before
engine queries or state creation, and explicit empty overrides never restore a
saved mode. Restricted Codex launches add a protected
`--no-daemon -c sandbox_mode="danger-full-access"` because Codex's own sandbox cannot start
under the guard; never weaken the guard to make it work. Every image build,
including the automatic build of a missing image, requires the exact
`HULL_JADE_MAINTENANCE=1`. `offline`, `mirror` and `provider` require host
Python 3, a same-host Unix rootless
Netavark service with Podman >= 4.9, Landlock ABI >= 3, a protected
installation with the guard in `network/bin`, and a current qualification
report. Managed launches run the gate when the current identity needs new
evidence. Direct manual launches use `--hull-qualify` to create the
required report. Restricted sessions run the image by its immutable ID and
never fall back to unrestricted networking. Provider sessions add protected `-c` overrides for
optional traffic before the user's arguments and forward `OPENAI_API_KEY` only
for the `openai-api` and `openai-api-docs` profiles of the default policy. `HULL_JADE_STATE_DIR` selects an
isolated `/hull-home` and conflicts with a nonempty `CODEX_HOME`; host CA
trust is opt-in and mounts one bundle read-only at `/hull-home/ca/bundle.pem`.
On SELinux the qualification identity probe reads the bundle from a private,
labeled, read-only copy that is removed after probing.

## Coding Style & Naming Conventions

Use Bash with `set -Eeuo pipefail`, quoted variables, and command arrays for
user-controlled arguments. Follow the script's four-space indentation. Prefer
small functions, actionable errors, lowercase `snake_case` local variables,
and uppercase environment/configuration variables. Write documentation,
comments, help, and messages in English.

## Change workflow and validation environments

Validate and close work in the session where it is developed, whether it is
a planned change or a maintenance update. Checks on other hosts, a real
installation or with the operator belong to the follow-up after closure.

- **Two cycles:** the continuous cycle takes planned changes and maintenance
  updates to `main`. The periodic cycle publishes a product release when
  the user asks. Use `hull-core` `docs/release-cycles.md` to choose the kind
  of work and follow the steps for each cycle.
- **Before the change starts:** while exploring, proposing or designing, a
  spike may run on another environment to answer one specific question. The
  design records the question, the environment, the command and the result.
  A spike is never a task.
- **During the change:** run every check the session supports. A check the
  session cannot run, or one that fails because of the session's
  environment, is recorded in `docs/validation.md` as unavailable in the
  session, with its reason. It moves to the follow-up and does not block
  closure. A failure caused by the change is fixed in the change.
- **Choosing the checks:** in `hull-core`, a change runs what
  `python3 -I tools/select-tests.py` prints for its files, and its record
  keeps that output with its `map sha256`. A wrapper adoption runs the
  checklist that `tools/propagate.py` prints for it, which covers only the
  wrapper's own image, profile and tests; the reference's record is the
  evidence for the shared tests that use only the fixture profiles.
- **Parallel checks:** an agent that can start subagents runs independent
  checks in parallel on a faster model: separate runner modes, unit runs in
  different images, log summaries. It checks each report against the logs
  before recording it, and the record names the checks that shared an
  engine. A check that failed because of another suite on the same engine
  runs again alone, and the record names both results. An agent without
  subagents runs the checks itself, in parallel processes where the tools
  allow.
- **Test storage in a session:** `$HOME`, `/tmp` and `/var/tmp` are `noexec`
  there. Point `HULL_TEST_TMPDIR` at a new directory on the workspace
  mount, and remove it afterwards, or tests with stubs fail for the
  session's reasons.
- **After closure:** runs on other environments are follow-up verification:
  runner modes on WSL and on the macOS Podman Machine, `tools/adoption-run.sh`,
  `tools/windows-validate.ps1` on Windows PowerShell 5.1, sessions opened on
  another host, and operator checks with real accounts. `tasks.md` lists
  them as plain bullets under "Follow-up after closure", never as
  checkboxes. `docs/validation.md` lists them as pending, then their results.
  Host runner modes run once per product release, after its `vX.Y.Z` tags,
  at the reference tag every wrapper pins. Its runs cover the reference
  tags since the previous product release. Their host follow-ups resolve to
  the product release record. Fix defects through the continuous cycle.

`CLAUDE.md` imports this file for Claude Code and holds nothing else: edit
only `AGENTS.md`.

## Testing Guidelines

An adoption of a reference tag runs the checklist that `tools/propagate.py`
of `hull-core` prints for it: the host unit tests of the reference
copy, the alignment and the agent profile, and the runner modes that exercise
Codex's own image, profile and tests. The shared tests that use only the
fixture profiles are not rerun here; the SHA-256 pin and the reference's record
are their evidence. A change to Codex's own files runs the modules and modes
that exercise them, for example `python3 -B -m unittest discover -s tests -p
test_wrapper.py -v` for the agent part or `bash tests/run-runtime.sh --network`
for the provider runtime.

Tests use Python's standard-library `unittest`; there is no coverage threshold.
Every script change must pass `bash -n` and `git diff --check`; run
`test_image_pins.py` after any `Containerfile` change. Verify argument order
and boundaries, default/parent mounts, spaces, symlinks, and shell mode. With
usable Podman, check image build, Codex startup, isolated `CODEX_HOME`
persistence, local Git worktrees, and child-container bind mounts through the
session container engine. Use disposable local repositories and configuration;
record unavailable checks separately from mock results.
`bash tests/run-runtime.sh` runs the runtime suites in a runner container (the
agent sandbox mounts `/tmp` noexec and cannot bind Unix sockets on its
workspace): `--wrapper` runs Codex's agent-part tests (`tests/test_wrapper.py`),
the default mode `tests/test_runtime.py`, and `--network-policy`, `--mux`,
`--network-feasibility`, `--qualification`, `--guard`, `--network`, `--setup`
(shared `test_setup.py`) and `--setup-runtime` the real rootless acceptance
modes. `--guard` and `--network` need the toolchain image
`localhost/hull-jade-guard-toolchain:development`; see `network/README.md`. Real
runtime checks require opt-in via `HULL_RUNTIME_TESTS=1`, a built image, a
same-host rootless service, and private host-visible `CODEX_TEST_ROOT`, or use
`bash tests/run-runtime.sh` for disposable native Linux volume storage. Use a
pseudo-terminal for interactive checks and pipes/files for nonterminal checks.
Cover concurrent reservation, signals, owned cleanup, and exit 125. Record results and
limitations in `docs/validation.md`; do not treat skipped or synthetic tests
as real engine verification, and do not use actual Codex credentials in tests.
The session engine cases need `localhost/hull-jade-engine:latest` and the
pinned alpine sample image in the runner's engine; they skip, asking to prepare
an image, without them.
Where no terminal attaches to a `--read-only` container through the runner's
Podman client, because the engine gives it a read-only `/dev` (the runtime
image's Podman 4.3.1 against Podman 5.8 with crun 1.27), the guarded terminal
tests skip with the engine's error (`tests/guard_terminal_probe.py`). Record
them as unavailable there. After closure, as follow-up, record an interactive
session opened on that host with its own client: it is the evidence for the
`container-isolation` scenario "Terminal attaches on an engine that mounts /dev
read-only".

## OpenSpec Workflow

For OpenSpec changes, keep proposal, delta specs, design, and tasks coherent.
Proposal work changes planning artifacts only; implement through the apply
workflow. Mark tasks complete after verification, synchronize delta specs into
main specs, and archive completed changes under dated directories.

## Commit & Pull Request Guidelines

Use concise imperative subjects, such as `Add Git worktree parent mount option`.
Keep commits focused. PRs should explain behavior changes, list verification,
identify security/mount changes, and update `README.md` when usage changes.

## Security & Configuration

Treat Codex configuration and the host Podman socket as sensitive. Never
expose the host Podman API socket to a session. The session container engine
shares the session's network namespace, mounts only the workspace and the
library's read-only image store, holds no secrets, and keeps only its documented
hardening exceptions (design D4 of the reference's session engine change, and
the startup step that delegates the engine's own cgroup subtree, design D1 of
`support-nested-systemd-containers`); never widen them to make a nested tool
work. Only that startup step runs as the root of the engine's user namespace;
the launcher's commands in the engine run as its `podman` user. Disabled YOLO
does not override native flags or settings. Never embed
credentials or add `--privileged`. Preserve absolute workspace paths for child
bind mounts. Parent mounting is opt-in and exposes all contents read/write;
sensitive roots (`/`, system directories, `/tmp`, the physical home,
`/mnt/<letter>` and the Windows system and profile folders on those drives)
are refused unless exactly `HULL_JADE_ALLOW_UNSAFE_WORKSPACE=1`.
Do not broaden mounts beyond that documented behavior. Every session drops all
capabilities, sets no-new-privileges and has validated, inspected memory, CPU
and process budgets (`HULL_JADE_MEMORY_LIMIT`/`CPU_LIMIT`/`PIDS_LIMIT`,
defaults 4g/2/512) plus an optional `HULL_JADE_RUN_TIMEOUT`; never add
capabilities back or weaken a budget the engine can enforce to fix a tool. A
budget whose cgroup v2 controller the rootless engine does not delegate
(`Host.CgroupControllers`) is omitted, announced and bound into the
qualification identity; never require host changes to delegate it. Reported
controllers count as delegated only with the `systemd` cgroup manager
(`Host.CgroupManager`): a rootless `cgroupfs` engine reports controllers but
applies no limits, so it delegates none (`delegated()` in
`network/agent_budgets.py`, mirrored in `launcher/core.sh`). The process
budget alone falls back to a soft and hard process rlimit when the engine
kernel (`Host.Kernel`) is Linux 5.14 or later, which counts it per user
namespace; the mechanism (`cgroup`, `rlimit` or `none`) is one rule in
`network/agent_budgets.py` and `launcher/core.sh`, verified and qualified like
a cgroup budget. Each container's first process sets that limit: a fixed
`/bin/sh` step for the agent and the proxy, the startup program for the engine.
Never use `--ulimit nproc`: the engine applies it before it creates the
container's user namespace, so the kernel counts every container of the user
against it. Sessions
mask `/run/secrets` and `/dev/shm` with empty read-only tmpfs mounts and leave
`/dev` and its `devpts` to the engine (an explicit `devpts` gets
`ptmxmode=000`, so no pseudo-terminal can be opened); do not reintroduce
`--read-only-tmpfs=false` or a writable `/dev/shm`. The runtime recipe fetches
Debian packages over verified HTTPS only; the host CA reaches builds only as the
`build-ca` secret. Image inputs are pinned in
`Containerfile` and change only through the procedure "Updating pinned image
inputs" in the README's Codex notes (`agent/readme-notes.md`).
