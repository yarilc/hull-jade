## ADDED Requirements

### Requirement: Launch inputs on SELinux hosts
Every restricted launch SHALL mount staged, verified copies of the release files it binds, with a private container label. Every launch or image build with host CA trust enabled SHALL mount or pass a private `0400` staged copy of the selected host CA bundle from the labeled session directory or a labeled temporary build stage. On SELinux engines, a launch SHALL label only copies and directories it creates, including its new session directory before anything is created in it, and SHALL stop before container creation when an existing wrapper-owned directory it mounts has no container-accessible label.

#### Scenario: Guard from a release that containers cannot map
- **WHEN** SELinux is enforcing and the release lives where confined containers cannot map or read its files
- **THEN** the session runs a staged copy of the guard whose digest matches the verified guard, with staged copies of the resolver configuration and, in mirror and provider modes, of the relay modules
- **AND** the release files keep their labels and the copies are removed with the session

#### Scenario: Existing directory without a container label
- **WHEN** SELinux is enabled and an existing state directory or toolchain library that the launch mounts has neither the shared container label nor a fixed filesystem context
- **THEN** the launch stops before creating the container, names the directory and directs the operator to rerun setup or to label that directory
- **AND** the launch does not relabel the directory

#### Scenario: Directory created by the launch
- **WHEN** SELinux is enabled and the launch creates a new state directory or toolchain library
- **THEN** it gives that new empty directory the shared container label before mounting it

#### Scenario: Session directory on an SELinux engine
- **WHEN** SELinux is enforcing and a launch creates its private session directory, in the egress runtime directory or the temporary directory
- **THEN** the new empty directory gets the shared container label before any session file is created in it
- **AND** the egress proxy can read its configuration and write its transport and logs, and the agent and the session container engine can read the session files mounted into them
- **AND** a failure to label it stops the launch before any container is created

#### Scenario: Host CA bundle on an SELinux engine
- **WHEN** SELinux is enforcing and a launch runs with host CA trust enabled for a custom bundle file in the operator's home directory
- **THEN** the launch writes a private `0400` copy of the bundle into the labeled session directory and mounts that copy read-only into the agent container (and into the session container engine when active)
- **AND** confined containers read the staged bundle without relabeling the operator's original file, and the staged copy is removed at shutdown

#### Scenario: Image build with host CA bundle on an SELinux engine
- **WHEN** SELinux is enforcing and `--container-build`, an on-demand build, or setup's guard-toolchain build runs with host CA trust enabled
- **THEN** the build creates a private temporary stage directory, gives the empty directory the shared container label before writing the `0400` bundle copy, passes the staged copy as `id=build-ca`, and removes the stage directory afterwards
- **AND** a failure to label the stage directory stops the build before invoking `podman build` and removes the stage directory

#### Scenario: Engine without SELinux
- **WHEN** the verified engine reports SELinux disabled
- **THEN** no label check or labeling takes place, and launches still mount staged release copies and staged host CA copies

#### Scenario: Operator workspace
- **WHEN** the operator's workspace has a label that confined containers cannot use
- **THEN** the launch neither labels nor checks it, and the engine reports any denial

## MODIFIED Requirements

### Requirement: Document persistent state protection

`docs/security.md` (linked from `README.md`) SHALL explain the default shared host `~/.codex` and its `CODEX_HOME` override, the isolated `CODEX_CONTAINER_STATE_DIR` home with its ownership, privacy and placement checks and its conflict with `CODEX_HOME`, and that unsetting it returns to shared state while the dedicated directory stays on disk. The Codex notes in `README.md` SHALL state that the isolated home holds its own configuration and sessions, that nothing is copied between the two, and that it needs a separate sign-in.

#### Scenario: User selects an isolated home
- **WHEN** a user reads about `CODEX_CONTAINER_STATE_DIR` in `docs/security.md` and the Codex notes
- **THEN** they learn that it replaces the shared `CODEX_HOME`, requires `CODEX_HOME` unset, must be caller-owned, private and outside the workspace, and requires a separate login

#### Scenario: Existing user migrates
- **WHEN** an existing user reads how to move between shared and isolated state
- **THEN** they learn that the isolated home must be private (`0700` on native storage) and that the wrapper never runs a recursive `chmod`
- **AND** that unsetting `CODEX_CONTAINER_STATE_DIR` selects the shared state again, the dedicated directory stays on disk, and configuration and sessions are not copied between them

### Requirement: Document temporary storage boundaries
Help and `docs/security.md` (linked from `README.md`) SHALL state the `/tmp`, `/var/tmp`, `/run` and ephemeral home capacities and that all four are `noexec`. They SHALL state that budgets and tmpfs sizes do not limit workspace or state storage growth.

#### Scenario: User plans temporary storage
- **WHEN** a user reads the storage guidance in help or `docs/security.md`
- **THEN** they find all four mount capacities, the `noexec` policy, and that the sizes do not bound persistent storage

### Requirement: Hardening controls are documented
Wrapper help and `docs/security.md` (linked from `README.md`) SHALL document the budget variables with defaults and accepted formats, the lifetime variable, the unsafe-workspace override with the refused directories, and that capabilities are dropped in every mode. They SHALL document the process rlimit fallback, its per-session scope, the condition under which it applies, and that memory and CPU have no fallback. They SHALL state that budgets and tmpfs sizes do not bound workspace or state storage growth. Help SHALL remain free of engine queries and state creation.

#### Scenario: Operator reads wrapper help
- **WHEN** the operator runs `--container-help`
- **THEN** the output lists `CODEX_CONTAINER_MEMORY_LIMIT`, `CODEX_CONTAINER_CPU_LIMIT`, `CODEX_CONTAINER_PIDS_LIMIT`, `CODEX_CONTAINER_RUN_TIMEOUT` and `CODEX_CONTAINER_ALLOW_UNSAFE_WORKSPACE` with their defaults
- **AND** it states that capabilities are dropped and budgets do not limit persistent storage
- **AND** no engine query or state creation occurs

#### Scenario: Operator reads about the process rlimit fallback
- **WHEN** the operator reads `docs/security.md` or wrapper help
- **THEN** it states that, without the `pids` controller, the process budget is enforced through the process rlimit per session when the host counts it per container
- **AND** it states that the usable process count is slightly below the budget because of container startup tasks
