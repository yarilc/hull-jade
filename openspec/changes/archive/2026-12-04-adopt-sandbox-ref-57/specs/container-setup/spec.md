# Spec Delta

## ADDED Requirements

### Requirement: Portable host wrapper preferences for machine recovery
When a host sandbox data directory is active, setup SHALL save versioned non-secret portable preferences (`schema_version: 1`: `wrapper`, `network`, `auth`, `state_mode`, `yolo`, `worktree`, budgets, `run_timeout`, `trust_ca`) atomically to `<host_root>/codex-container/preferences.json` upon activation. On a fresh machine with no guest `setup.json`, setup SHALL validate and load `preferences.json` to seed defaults without auto-migrating guest credentials.

#### Scenario: Portable preferences saved on activation
- **WHEN** setup activates a release with a host sandbox data directory active
- **THEN** setup writes `<host_root>/codex-container/preferences.json` atomically with `schema_version: 1`, `wrapper: "codex-container"`, and only non-secret portable settings (omitting guest-local paths, image IDs, and credentials)

#### Scenario: Fresh Podman Machine seeds defaults from host preferences
- **WHEN** the Podman Machine was recreated so no guest `setup.json` exists, `<host_root>/codex-container/preferences.json` exists, and the operator runs `--container-setup` or `--container-advanced-setup`
- **THEN** setup validates `preferences.json`, seeds the questionnaire defaults (including `state_mode` mapping to `<host_root>/codex-container/config` or `<host_root>/codex-container/state`, `worktree`, `auth`, and saved budgets/lifetime in advanced setup), and neither copies nor imports guest-local credentials

#### Scenario: Malformed or untrusted host preferences refused
- **WHEN** `<host_root>/codex-container/preferences.json` is a symlink, has an unsupported schema version, contains unknown fields, mismatches `codex-container`, or fails privacy validation
- **THEN** setup fails naming `preferences.json` before mutating installation state or preparing images

### Requirement: Post-setup saved toolchain restore prompt
After setup activates a release and finishes re-verification while a host sandbox data directory is active, if `<host_root>/shared/toolchains/` holds saved recipes not installed in the guest library, setup SHALL list them and offer interactively to restore them. Declining or encountering a restore failure SHALL NOT fail or roll back the activated release.

#### Scenario: Operator accepts post-setup toolchain restore
- **WHEN** setup activates a release on a fresh machine while `<host_root>/shared/toolchains/` contains saved recipes absent from the guest library and the operator answers yes
- **THEN** setup invokes `--container-toolchain restore` using the activated release so missing toolchains are installed in dependency order and verified against the new runtime image

#### Scenario: Operator declines post-setup toolchain restore
- **WHEN** saved host toolchain recipes are missing from the guest library and the operator declines the post-setup restore prompt
- **THEN** setup completes normally, keeps the activated release ready, and prints `codex-container --container-toolchain restore` for later use

#### Scenario: Restore failure does not roll back the activated sandbox
- **WHEN** the operator accepts the post-setup restore prompt and one or more saved recipes fail to restore
- **THEN** setup reports the restore failure and retry command, keeps the activated release ready, and does not roll back the sandbox installation

#### Scenario: No prompt when all saved toolchains are already installed
- **WHEN** no host recipe directory exists or every saved recipe under `<host_root>/shared/toolchains/` is already present in the guest library
- **THEN** setup displays no toolchain restore prompt

## MODIFIED Requirements

### Requirement: Installed host prerequisites only
Setup SHALL check that Podman is installed and supports Linux rootless operation, and diagnose missing user-session, rootless, native-storage and mode dependencies with actionable guidance. It SHALL NOT install packages, escalate privileges, edit subordinate IDs, enable lingering or edit system-wide WSL config. On macOS and Windows, the host entry MAY initialize and configure the user-scoped dedicated Podman Machine via `podman` without privilege escalation or editing `.wslconfig` or `containers.conf`.

#### Scenario: Podman missing or rootless unavailable
- **WHEN** Podman is absent or the engine cannot operate rootlessly
- **THEN** setup stops before image operations and reports the prerequisite and next action
- **AND** no package manager, sudo command or rootful fallback runs

#### Scenario: Unsupported restricted platform
- **WHEN** the selected restricted mode fails the existing platform or enforcement prerequisites
- **THEN** setup reports that mode as unavailable and does not publish a ready configuration or select unrestricted mode automatically

#### Scenario: Dedicated Podman Machine preparation stays user-scoped
- **WHEN** macOS or Windows setup initializes or configures the dedicated `sandboxes` Podman Machine
- **THEN** it uses only the installed user-scoped `podman` CLI and writes shared machine settings under the user's `~/.config/sandboxes/machine.json`
- **AND** it does not install packages, escalate privileges, edit `~/.config/containers/containers.conf`, or edit `%USERPROFILE%\.wslconfig`

### Requirement: Basic setup questions and defaults
Basic setup SHALL ask for agent memory, CPU and process limits (`4g`, `2`, `512`), then whether to trust a host CA bundle (`no`) and if enabled a bundle file (`/etc/ssl/certs/ca-certificates.crt`) on first setup and reruns. When macOS or Windows dedicated machine pre-setup supplies a host-captured CA selection, basic setup SHALL apply it without re-prompting, resolving the guest's imported system bundle when enabled and verifying readability before image preparation.

#### Scenario: Effective default answers
- **WHEN** the user accepts the basic questionnaire defaults
- **THEN** setup records the three specified resource limits and leaves host CA trust disabled
- **AND** it does not ask for a bundle path

#### Scenario: CA opt-in inside a Podman Machine
- **WHEN** the user enables host CA trust during macOS or Windows dedicated machine pre-setup
- **THEN** guest basic setup applies host CA trust without prompting for CA trust again and selects the machine's imported system CA bundle automatically
- **AND** guest advanced setup proposes that imported system CA bundle as the default while still allowing a custom guest-readable bundle path
- **AND** setup requires a readable regular file before preparing images under the selected trust settings

#### Scenario: Basic setup skips advanced questions
- **WHEN** the user runs basic setup with a usable service
- **THEN** the only guest questions are the basic questionnaire (excluding the already-answered host CA question when provided by macOS or Windows pre-setup) and any outstanding acknowledgement for `provider`
- **AND** authentication uses the existing credentials or prints pending instructions without asking to log in

### Requirement: Workflow questionnaire with explicit defaults
Basic setup SHALL select Codex's `provider` mode and resolve omitted choices from advanced defaults, compatible saved settings, and host `preferences.json` on a fresh Podman Machine, subject to basic overrides for networking, resources, CA trust and `CODEX_YOLO`. With a host sandbox root active, default shared configuration SHALL be `<host_root>/codex-container/config` and default isolated state `<host_root>/codex-container/state`. Advanced setup SHALL offer the conditional choices and saved answers.

#### Scenario: First basic setup
- **WHEN** Codex is installed for the first time through basic setup
- **THEN** setup selects `provider` with account authentication (`openai-account`) and `CODEX_YOLO`
- **AND** it uses shared state (`<host_root>/codex-container/config` when a host sandbox root is active, or `~/.codex` on native Linux), the current workspace and the default installation, command and runtime paths

#### Scenario: Basic rerun over advanced preferences
- **WHEN** basic setup reruns over an installation with a saved mode different from `provider`
- **THEN** basic setup selects `provider`
- **AND** it retains applicable defaults for the other omitted settings, including a supported saved provider authentication method such as `api`

#### Scenario: First setup choices
- **WHEN** advanced setup runs with a reachable or startable same-host service
- **THEN** it offers `offline`, `mirror`, `provider` and `unrestricted`
- **AND** it defaults to `provider` with account authentication on a fresh install and offers saved choices on rerun
- **AND** it explains and collects the existing network, authentication, state, scope, paths, CA trust and authority choices where applicable

#### Scenario: Provider selected
- **WHEN** advanced setup selects Codex's provider mode
- **THEN** it offers account and API authentication, selects the corresponding `openai-account` or `openai-api` policy profile, and requires no API key during setup

#### Scenario: Previously saved network mode
- **WHEN** advanced setup reruns with saved preferences and a reachable or startable service
- **THEN** its network question proposes the saved mode, including explicit offline

### Requirement: Protected complete installation
Setup SHALL prepare all required files (including `launcher/core.sh` and `agent/launcher.sh`) in a native installation outside writable workspace, worktree-parent and state trees, validating ownership, ancestors and overlaps without repairing permissions or importing credentials. With `<host_root>` active, state mounts SHALL stay inside `<host_root>/codex-container/` and away from control/sibling paths, while workspaces stay outside `<host_root>`. Setup and smoke SHALL ignore `CODEX_CONTAINER_ENV_VARS` and `CODEX_CONTAINER_READONLY_STATE`.

#### Scenario: Checkout on a Windows mount
- **WHEN** setup runs from a checkout on a permission-emulating Windows filesystem and the user selects a valid native installation
- **THEN** it copies the required installation inputs to native storage and validates them there
- **AND** it does not require executing a compiled guard on the source mount

#### Scenario: Unsafe installation or state path
- **WHEN** a chosen path has unsafe ancestors, cannot enforce private permissions (and is not under a Windows host-NTFS-ACL-verified sandbox root on `drvfs`), or overlaps an application-writable mount
- **THEN** setup identifies the path and fails without modifying existing permissions or claiming completion

#### Scenario: Host sandbox control and sibling paths stay isolated from state mounts
- **WHEN** setup or a managed launch with `<host_root>` active selects a state directory that equals `<host_root>`, `<host_root>/codex-container`, or `<host_root>/shared`, or overlaps `machine.json`, `preferences.json`, `shared/mirrors/`, `shared/toolchains/`, or another wrapper's subtree
- **THEN** validation fails before image preparation or container launch naming the conflicting path

#### Scenario: Installed launcher core
- **WHEN** setup completes an installation
- **THEN** the release contains `launcher/core.sh` and `agent/launcher.sh` as protected files, and a managed launch refuses a release where either is writable by others

### Requirement: Saved budgets govern managed launches and verification
The managed launcher SHALL supply saved budgets and lifetime through `CODEX_CONTAINER_MEMORY_LIMIT`, `CODEX_CONTAINER_CPU_LIMIT`, `CODEX_CONTAINER_PIDS_LIMIT` and `CODEX_CONTAINER_RUN_TIMEOUT` when absent from the launch environment, while explicit variables take precedence. Setup smoke and qualification SHALL use saved values for every enforceable budget through cgroup controllers or the process rlimit fallback.

#### Scenario: Managed launch uses saved budgets
- **WHEN** the user launches through the managed command with no budget variables exported
- **THEN** the Codex container receives the saved budgets and lifetime
- **AND** a restricted launch reuses the setup report when it matches the current identity and is reusable, or qualifies the same settings for the current host

#### Scenario: Explicit override differs from qualified values
- **WHEN** the user exports `CODEX_CONTAINER_MEMORY_LIMIT=16g` for a restricted managed launch qualified with `4g`
- **THEN** the managed bootstrap qualifies the effective 16g limit and starts Codex only after qualification succeeds

#### Scenario: Smoke verifies saved values
- **WHEN** setup runs its installed smoke check
- **THEN** the smoke compares the effective cgroup limits of every cgroup-enforced budget with the saved budgets, not with ambient environment values
- **AND** when the process budget uses the rlimit fallback, it compares the effective soft and hard process rlimit with the saved process budget
- **AND** it requires every budget whose controller is missing to have no cgroup limit

#### Scenario: Setup plan names unenforced budgets
- **WHEN** setup runs on an engine that does not delegate the `cpu` controller
- **THEN** the setup plan lists the CPU budget as not enforced, with the missing controller, and setup continues without an extra question

#### Scenario: Setup plan names the process rlimit fallback
- **WHEN** setup runs on an engine that does not delegate the `pids` controller, on a host that counts the process rlimit per container
- **THEN** the setup plan lists the process budget as enforced through the process rlimit, with the missing controller, and setup continues without an extra question

#### Scenario: Setup plan names a cgroup manager without limits
- **WHEN** setup runs on a rootless engine with the `cgroupfs` cgroup manager that reports every controller
- **THEN** the setup plan lists no enforced cgroup budget, names the `cgroupfs` manager as the reason for the memory and CPU budgets, and lists the process budget mechanism
- **AND** setup continues without an extra question
