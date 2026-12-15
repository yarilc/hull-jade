# container-isolation Delta

## MODIFIED Requirements

### Requirement: Launch inputs on SELinux hosts
Restricted launches SHALL mount staged release files with `:Z`, and host CA trust SHALL stage a `0400` copy from a labeled directory. On SELinux engines, launches SHALL apply `:Z` to agent-exclusive scratch binds (`/hull-home`, `/hull-scratch`, `scratch_dirs`), label newly created session, project cache, and trusted mirror cache directories with `container_file_t:s0`, and fail closed without relabeling when any mounted existing wrapper-owned directory lacks a container label.

#### Scenario: Guard from a release that containers cannot map
- **WHEN** SELinux is enforcing and the release lives where confined containers cannot map or read its files
- **THEN** the session runs a staged copy of the guard whose digest matches the verified guard, with staged copies of the resolver configuration and, in mirror and provider modes, of the relay modules
- **AND** the release files keep their labels and the copies are removed with the session

#### Scenario: Existing directory without a container label
- **WHEN** SELinux is enabled and an existing state directory, toolchain library, toolchain state directory, project cache directory, or trusted mirror cache directory (`~/.cache/hull/mirror`) that the launch mounts has neither the shared container label nor a fixed filesystem context
- **THEN** the launch stops before creating the container, names the directory and directs the operator to rerun setup or to label that directory
- **AND** the launch does not relabel the directory

#### Scenario: Directory created by the launch
- **WHEN** SELinux is enabled and the launch creates a new state directory, toolchain library, project cache directory, or trusted mirror cache directory
- **THEN** it gives that new empty directory the shared container label (`container_file_t:s0`) before mounting it

#### Scenario: Per-session scratch directories receive private container isolation on SELinux
- **WHEN** SELinux is enforcing and a session starts with guest scratch `/hull-home` and `/hull-scratch`
- **THEN** those agent-exclusive scratch bind mounts receive private per-container SELinux MCS labels (`:Z`) while the shared proxy/agent egress session directory and trusted mirror cache keep the shared `container_file_t:s0` label

#### Scenario: Session directory on an SELinux engine
- **WHEN** SELinux is enforcing and a launch creates its private session directory, in the egress runtime directory or the scratch directory
- **THEN** the new empty directory gets the shared container label before any session file is created in it
- **AND** the egress proxy can read its configuration and write its transport and logs, and the agent and the session container engine can read the session files mounted into them
- **AND** a failure to label it stops the launch before any container is created

#### Scenario: Host CA bundle on an SELinux engine
- **WHEN** SELinux is enforcing and a launch runs with host CA trust enabled for a custom bundle file in the operator's home directory
- **THEN** the launch writes a private `0400` copy of the bundle into the labeled session directory and mounts that copy read-only into the agent container (and into the session container engine when active)
- **AND** confined containers read the staged bundle without relabeling the operator's original file, and the staged copy is removed at shutdown

#### Scenario: Image build with host CA bundle on an SELinux engine
- **WHEN** SELinux is enforcing and `--hull-build`, an on-demand build, or setup's guard-toolchain build runs with host CA trust enabled
- **THEN** the build creates a private temporary stage directory, gives the empty directory the shared container label before writing the `0400` bundle copy, passes the staged copy as `id=build-ca`, and removes the stage directory afterwards
- **AND** a failure to label the stage directory stops the build before invoking `podman build` and removes the stage directory

#### Scenario: Engine without SELinux
- **WHEN** the verified engine reports SELinux disabled
- **THEN** no label check or labeling takes place, and launches still mount staged release copies and staged host CA copies

#### Scenario: Operator workspace
- **WHEN** the operator's workspace has a label that confined containers cannot use
- **THEN** the launch neither labels nor checks it, and the engine reports any denial

### Requirement: Ephemeral home disables image copy-up
When a session mounts an ephemeral `/hull-home` in shared-state or read-only-state mode, the mount SHALL bind a freshly created empty per-session guest scratch directory so the ephemeral home starts completely empty, inherits no image-layer files, caches, or root-owned directories, and never triggers image copy-up below nested state mounts.

#### Scenario: Ephemeral home does not copy image-layer files
- **WHEN** a session starts in shared-state or read-only-state mode with a guest-scratch ephemeral `/hull-home` and a nested mount below `/hull-home` (such as `/hull-home/.config/<dir>`)
- **THEN** `/hull-home` starts completely empty with no image-layer files or root-owned caches
- **AND** intermediate mount-point directories created inside that scratch directory are owned by the mapped caller and removed when the session ends

### Requirement: Writable ephemeral runtime locations
The wrapper SHALL provide writable temporary storage in `/tmp`, `/var/tmp` and, without a writable isolated home, an ephemeral per-session guest-scratch home at `/hull-home` for the mapped runtime user, plus `/hull-scratch` and `/hull-cache` guest storage. `/run` SHALL be an ephemeral tmpfs that the mapped runtime user cannot write. It SHALL mount persistent `CODEX_HOME` within that home and SHALL discard ephemeral session writes when the container is removed.

#### Scenario: Temporary and home writes succeed
- **WHEN** the mapped user creates files in `/tmp`, `/var/tmp`, `/hull-scratch` and in `/hull-home` outside `.codex`
- **THEN** those writes succeed without changing the image filesystem
- **AND** those files are absent in a fresh session
- **AND** writes inside `.codex` remain persistent
- **AND** a write to `/run` fails

### Requirement: Engine-provided device mounts allow pseudo-terminals
Every Codex and shell container SHALL keep automatic read-only tmpfs provisioning enabled and SHALL NOT mount its own `/dev` or `devpts`, so that the engine provides `/dev` and a `devpts` that allows pseudo-terminals. It SHALL mask `/dev/shm` with an empty read-only tmpfs. Automatic provisioning SHALL add no writable path beyond the explicit temporary mounts and the engine's `/dev`.

#### Scenario: Terminal attaches on an engine that mounts /dev read-only
- **WHEN** an interactive session starts with a terminal on Podman 5 with crun 1.27
- **THEN** the terminal attaches and Codex starts without any host configuration change
- **AND** `/dev/pts` is present and `/dev/shm` is read-only and empty

#### Scenario: Pseudo-terminals are available to tools
- **WHEN** a process inside the session opens a pseudo-terminal, as an interactive tool run by Codex or in the shell does
- **THEN** the allocation succeeds through `/dev/ptmx` and returns a terminal under `/dev/pts`

#### Scenario: Device masks stay empty and read-only
- **WHEN** a process inside the session lists or writes `/dev/shm` or `/run/secrets`
- **THEN** both are empty and the write fails

#### Scenario: Temporary mounts keep their Codex policy
- **WHEN** a session starts
- **THEN** `/tmp` keeps its 128 MiB and `/var/tmp` its 64 MiB `noexec` policy, and `/run` its 32 MiB capacity
- **AND** no writable `/var/log` tmpfs or writable `/dev/shm` is introduced by automatic provisioning

### Requirement: Read-only state
`HULL_JADE_READONLY_STATE`, a boolean (`1`, `true`, `yes`; empty, `0`, `false`, `no`), SHALL mount the configuration directory read-only at `/hull-home/.codex` below the ephemeral home, taken from the selected shared state (including `<host_root>/hull-jade/config` when active) or from the isolated home. That directory SHALL already exist and be accessible; the launcher SHALL NOT create it, check its owner or privacy, or pass it as writable, and SHALL NOT mount the isolated home itself.

#### Scenario: Read-only shared state
- **WHEN** `HULL_JADE_READONLY_STATE=1` is set and `~/.codex` exists
- **THEN** the session sees `/hull-home/.codex` read-only and writes there fail
- **AND** `/hull-cache` is backed by ephemeral per-session scratch without mutating persistent project cache

#### Scenario: Missing state
- **WHEN** read-only state is selected and the configuration directory does not exist
- **THEN** the launch stops before the engine and names the missing directory

#### Scenario: Read-only host-backed state on a Podman Machine
- **WHEN** `HULL_JADE_READONLY_STATE=1` is set on a managed macOS or Windows launch with `<host_root>` active and `<host_root>/hull-jade/config` exists
- **THEN** `<host_root>/hull-jade/config` is mounted read-only at `/hull-home/.codex` and writes there fail
- **AND** the wrapper does not create missing state directories or treat the directory as writable

#### Scenario: Inaccessible read-only state
- **WHEN** read-only state is selected and the configuration directory exists but the caller cannot enter it
- **THEN** the launch stops before image operations with a prefixed error naming that directory, without a shell error

### Requirement: Bounded noexec temporary storage
In Codex and shell sessions, the wrapper SHALL cap the `/tmp` tmpfs at 128 MiB, `/var/tmp` at 64 MiB and `/run` at 32 MiB, independently of YOLO and of the session container engine. These and the guest-scratch ephemeral home SHALL be writable with `nosuid`, `nodev` and `noexec`; `/tmp` and `/var/tmp` SHALL have mode 1777 and the home mode 0700. The Codex profile SHALL NOT declare executable temporary storage (`native.exec_tmp`). These caps SHALL NOT change persistent bind mounts.

#### Scenario: Finite capacities in either session mode
- **WHEN** a Codex or shell session starts with either YOLO setting, with or without a session container engine
- **THEN** `/tmp` has a 134217728-byte, `/var/tmp` a 67108864-byte and `/run` a 33554432-byte tmpfs capacity, and the ephemeral home is a guest-scratch directory, not a tmpfs
- **AND** each keeps `nosuid`, `nodev` and `noexec`

#### Scenario: Temporary executables are refused
- **WHEN** the mapped user copies an executable into `/tmp`, `/var/tmp`, `/run`, `/hull-cache` or `/hull-home` outside persistent state and runs it directly
- **THEN** the mount policy prevents execution, and ordinary file writes remain possible

#### Scenario: Exhaust a bounded mount
- **WHEN** a write would exceed the available capacity of `/tmp`, `/var/tmp` or `/run`
- **THEN** the write fails instead of expanding that mount beyond its configured capacity
- **AND** persistent workspace and state mounts retain their existing capacities and access

#### Scenario: Var tmp contents are ephemeral
- **WHEN** a session writes files under `/var/tmp`, exits, and a new session starts
- **THEN** the previous files are absent and `/var/tmp` retains its 64 MiB capacity

#### Scenario: Dedicated executable scratch and noexec cache
- **WHEN** a session writes and runs a compiled binary under `/hull-scratch` and attempts to execute a binary under `/hull-cache`
- **THEN** execution succeeds in `/hull-scratch` (on an executable native guest filesystem) and is denied in `/hull-cache`
- **AND** `hull-egress-guard` continues granting Landlock `MAKE_SOCK` exclusively to `/tmp`, `/run`, and `/var/tmp` `tmpfs`

### Requirement: Document temporary storage boundaries
Help and `docs/security.md` (linked from `README.md`) SHALL state the `/tmp`, `/var/tmp` and `/run` capacities, that they and the guest-scratch ephemeral home are `noexec`, and that `/hull-cache` and `/hull-scratch` are native guest storage. They SHALL state that budgets and tmpfs sizes do not limit workspace or state storage growth.

#### Scenario: User plans temporary storage
- **WHEN** a user reads the storage guidance in help or `docs/security.md`
- **THEN** they find the three `tmpfs` capacities, the `noexec` policy, the guest cache and scratch mounts, and that the sizes do not bound persistent storage
