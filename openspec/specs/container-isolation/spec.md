# container-isolation Specification

## Purpose

Protect the runtime image from session writes while retaining writable project files, persistent Codex state, and temporary storage.

## Requirements

### Requirement: Read-only image filesystem in all session modes
The wrapper SHALL launch Codex and shell sessions with the image root filesystem mounted read-only, independently of the session container engine and `HULL_JADE_YOLO`. Explicit workspace and state mounts and temporary filesystems SHALL be writable exceptions.

#### Scenario: Image files cannot be modified
- **WHEN** a session starts in either Codex or shell mode, with or without a session container engine
- **THEN** the container root mount is read-only
- **AND** attempts to modify image files outside writable mounts fail because the filesystem is read-only

#### Scenario: YOLO retains filesystem protection
- **WHEN** the wrapper starts Codex with `HULL_JADE_YOLO=1`
- **THEN** the root filesystem remains read-only

### Requirement: Preserve writable persistent mounts

The wrapper SHALL retain the existing writable workspace selection and the host `CODEX_HOME` bind mounted at `/hull-home/.codex`. Their contents SHALL persist across sessions, and workspace paths and working directory SHALL retain their existing semantics.

#### Scenario: Workspace and state persist
- **WHEN** a session writes files in the workspace and in `/hull-home/.codex` and exits
- **THEN** a later session with the same host directories can read those files

#### Scenario: Parent workspace remains writable
- **WHEN** a session starts with `--hull-git-worktree`
- **THEN** the existing immediate-parent workspace bind remains read/write at its identical absolute path

### Requirement: Writable ephemeral runtime locations
The wrapper SHALL provide writable temporary storage in `/tmp`, `/var/tmp` and, without a writable isolated home, an ephemeral per-session guest-scratch home at `/hull-home` for the mapped runtime user, plus `/hull-scratch` and `/hull-cache` guest storage. `/run` SHALL be an ephemeral tmpfs that the mapped runtime user cannot write. It SHALL mount persistent `CODEX_HOME` within that home and SHALL discard ephemeral session writes when the container is removed.

#### Scenario: Temporary and home writes succeed
- **WHEN** the mapped user creates files in `/tmp`, `/var/tmp`, `/hull-scratch` and in `/hull-home` outside `.codex`
- **THEN** those writes succeed without changing the image filesystem
- **AND** those files are absent in a fresh session
- **AND** writes inside `.codex` remain persistent
- **AND** a write to `/run` fails

### Requirement: Private persistent state directory
Without `HULL_JADE_STATE_DIR`, the wrapper SHALL use `${CODEX_HOME:-$HOME/.codex}` on Linux, or `<host_root>/hull-jade/config` when a host sandbox root is active without `CODEX_HOME`, mounted read/write at `/hull-home/.codex`. It SHALL create missing directories privately, check ownership and access, and reject group/other bits except strictly inside a Windows host-NTFS-ACL-verified sandbox root on confirmed `drvfs`/`9p`.

#### Scenario: Create private state
- **WHEN** the selected state directory is absent on a filesystem enforcing Unix permissions
- **THEN** the wrapper creates it with mode `0700` and validates its ownership and access before image inspection, building, or startup
- **AND** the state creation mask does not change subsequent workspace file creation policy

#### Scenario: Existing valid state through a symbolic path
- **WHEN** `CODEX_HOME` names an accessible caller-owned private directory through an absolute path containing a symbolic link
- **THEN** the wrapper uses the resolved physical absolute directory as the persistent bind source
- **AND** existing state contents remain available without copying or migration

#### Scenario: Relative or unsafe configuration path
- **WHEN** `CODEX_HOME` is relative or contains a colon, CR or LF
- **THEN** the launch stops before any engine query and names `CODEX_HOME`

#### Scenario: Reject insecure or inaccessible state
- **WHEN** state is not a directory, belongs to another user, grants group/other permissions, is inaccessible, or cannot be resolved
- **THEN** the wrapper exits nonzero before image inspection, building, or startup
- **AND** the error identifies the directory and suggests permission correction or a private `CODEX_HOME` as appropriate
- **AND** the wrapper does not change existing permissions or ownership recursively or silently repair the directory

#### Scenario: Filesystem does not enforce private modes
- **WHEN** state creation succeeds but the filesystem does not enforce user-only permissions and the path is not under a Windows host-NTFS-ACL-verified sandbox root
- **THEN** startup fails with guidance to select private storage on a filesystem enforcing Unix permissions

#### Scenario: Help has no state side effects
- **WHEN** `--hull-help` is requested with missing or insecure state
- **THEN** help succeeds without creating, validating, or modifying the state directory

#### Scenario: Protected installation outside state
- **WHEN** a restricted session starts and the wrapper checkout, guard, policy or profile lies inside the state directory or the workspace
- **THEN** startup fails before the agent runs

#### Scenario: Host-backed shared state on a Podman Machine
- **WHEN** a managed macOS or Windows launch has a verified host sandbox root and no `CODEX_HOME` or `HULL_JADE_STATE_DIR` override
- **THEN** `<host_root>/hull-jade/config` is mounted read/write at `/hull-home/.codex`
- **AND** Codex configuration and sign-ins written there remain available after exit and after Podman Machine recreation and setup

#### Scenario: Host-NTFS-ACL-verified Windows sandbox root admitted on drvfs
- **WHEN** the Windows entry verified user-only NTFS ACLs and non-reparse-point safety on `%USERPROFILE%\.config\hull`, forwarded the trusted host sandbox root into WSL, and the selected Codex state path resolves strictly inside that root on a confirmed `drvfs`/`9p` mount
- **THEN** the wrapper accepts the accessible non-symlink directory without requiring POSIX mode bits on `drvfs`
- **AND** native Linux paths, macOS `virtiofs` paths, and `drvfs` paths outside the verified sandbox root still require strict POSIX `0700` permissions

### Requirement: Document persistent state protection

`docs/security.md` (linked from `README.md`) SHALL explain the default shared host `~/.codex` and its `CODEX_HOME` override, the isolated `HULL_JADE_STATE_DIR` home with its ownership, privacy and placement checks and its conflict with `CODEX_HOME`, and that unsetting it returns to shared state while the dedicated directory stays on disk. The Codex notes in `README.md` SHALL state that the isolated home holds its own configuration and sessions, that nothing is copied between the two, and that it needs a separate sign-in.

#### Scenario: User selects an isolated home
- **WHEN** a user reads about `HULL_JADE_STATE_DIR` in `docs/security.md` and the Codex notes
- **THEN** they learn that it replaces the shared `CODEX_HOME`, requires `CODEX_HOME` unset, must be caller-owned, private and outside the workspace, and requires a separate login

#### Scenario: Existing user migrates
- **WHEN** an existing user reads how to move between shared and isolated state
- **THEN** they learn that the isolated home must be private (`0700` on native storage) and that the wrapper never runs a recursive `chmod`
- **AND** that unsetting `HULL_JADE_STATE_DIR` selects the shared state again, the dedicated directory stays on disk, and configuration and sessions are not copied between them

### Requirement: Document temporary storage boundaries
Help and `docs/security.md` (linked from `README.md`) SHALL state the `/tmp`, `/var/tmp` and `/run` capacities, that they and the guest-scratch ephemeral home are `noexec`, and that `/hull-cache` and `/hull-scratch` are native guest storage. They SHALL state that budgets and tmpfs sizes do not limit workspace or state storage growth.

#### Scenario: User plans temporary storage
- **WHEN** a user reads the storage guidance in help or `docs/security.md`
- **THEN** they find the three `tmpfs` capacities, the `noexec` policy, the guest cache and scratch mounts, and that the sizes do not bound persistent storage

### Requirement: Sessions have explicit resource budgets
Every Codex and shell container SHALL be created with a memory limit, a CPU limit and a process limit for each budget whose cgroup v2 controller (`memory`, `cpu`, `pids`) the verified rootless engine delegates. The defaults SHALL be 6 GiB memory, 4 CPUs and 1024 processes. `HULL_JADE_MEMORY_LIMIT`, `HULL_JADE_CPU_LIMIT` and `HULL_JADE_PIDS_LIMIT` SHALL override them. Only an unset variable SHALL select its default; no value SHALL disable a budget, and only a missing controller SHALL leave it unenforced.

#### Scenario: Accepted formats
- **WHEN** the operator sets a budget variable
- **THEN** memory accepts a positive integer with unit `k`, `m` or `g`, CPU accepts a positive decimal with at most three fractional digits up to 1024, and the process limit accepts an integer from 1 to 4194304

#### Scenario: Default budgets
- **WHEN** a session starts with none of the budget variables set on an engine delegating the `cpu`, `memory` and `pids` controllers
- **THEN** the container is created with 6 GiB memory, 4 CPUs and 1024 processes

#### Scenario: Operator overrides budgets
- **WHEN** the operator sets `HULL_JADE_MEMORY_LIMIT=8g`, `HULL_JADE_CPU_LIMIT=1.5` and `HULL_JADE_PIDS_LIMIT=1024` on an engine delegating all three controllers
- **THEN** the container is created with exactly those limits

#### Scenario: Invalid or unbounded budget value
- **WHEN** a budget variable is set but empty or whitespace, zero, negative, `-1`, `max`, non-numeric, out of range, or has an unsupported unit
- **THEN** the wrapper exits with status 1 and names the variable before any engine query, state creation or image operation

#### Scenario: Controller not delegated
- **WHEN** the verified engine does not delegate the `cpu` controller
- **THEN** the container is created without a CPU limit, while the memory and process limits are still applied when their controllers are delegated
- **AND** the session continues and prints a notice naming the unenforced CPU budget and why it is unenforced

#### Scenario: Process controller not delegated
- **WHEN** the verified engine does not delegate the `pids` controller
- **THEN** the container is created with an explicitly unlimited cgroup process setting, so no engine default requests the missing controller
- **AND** the process budget follows the process rlimit fallback

### Requirement: Resource budgets are verified, not assumed
Before starting the application, each launch SHALL inspect the created container and require each cgroup-enforced budget to equal its selected value and each budget whose controller is not delegated to have no cgroup limit. A mismatch or missing enforced limit SHALL stop startup with an actionable diagnostic, without a retry using weaker limits. Runtime verification SHALL measure the effective cgroup v2 limits inside the session in the same way.

#### Scenario: Engine ignores a budget
- **WHEN** the created container reports no limit or a different limit for a budget whose controller the engine delegates
- **THEN** the wrapper removes only its own container and exits non-zero before the application starts
- **AND** the diagnostic names rootless cgroup v2 controller delegation and the controllers the engine reported

#### Scenario: Unenforced budget unexpectedly present
- **WHEN** the created container reports a cgroup limit for a budget whose controller the engine does not delegate
- **THEN** the wrapper removes only its own container and exits non-zero before the application starts

#### Scenario: Effective limits are measured
- **WHEN** the real-engine runtime checks run a session with default and overridden budgets
- **THEN** the container's cgroup v2 `memory.max`, `pids.max` and `cpu.max` match the selected budgets for every delegated controller, and are absent or unlimited for the others
- **AND** on the process rlimit fallback, the session's soft and hard process rlimit equal the selected process budget
- **AND** a process count beyond the process limit fails inside the session, unless the process budget is unenforced

### Requirement: Hardening controls are documented
Wrapper help and `docs/security.md` (linked from `README.md`) SHALL document the budget variables with defaults and accepted formats, the lifetime variable, the unsafe-workspace override with the refused directories, and that capabilities are dropped in every mode. They SHALL document the process rlimit fallback, its per-session scope, the condition under which it applies, and that memory and CPU have no fallback. They SHALL state that budgets and tmpfs sizes do not bound workspace or state storage growth. Help SHALL remain free of engine queries and state creation.

#### Scenario: Operator reads wrapper help
- **WHEN** the operator runs `--hull-help`
- **THEN** the output lists `HULL_JADE_MEMORY_LIMIT`, `HULL_JADE_CPU_LIMIT`, `HULL_JADE_PIDS_LIMIT`, `HULL_JADE_RUN_TIMEOUT` and `HULL_JADE_ALLOW_UNSAFE_WORKSPACE` with their defaults
- **AND** it states that capabilities are dropped and budgets do not limit persistent storage
- **AND** no engine query or state creation occurs

#### Scenario: Operator reads about the process rlimit fallback
- **WHEN** the operator reads `docs/security.md` or wrapper help
- **THEN** it states that, without the `pids` controller, the process budget is enforced through the process rlimit per session when the host counts it per container
- **AND** it states that the usable process count is slightly below the budget because of container startup tasks

### Requirement: Explicit isolated application home
A nonempty `HULL_JADE_STATE_DIR` SHALL select a dedicated writable home mounted at `/hull-home`, containing Codex state, caches and other home data, with `CODEX_HOME=/hull-home/.codex`. It SHALL be an absolute path without colon, CR or LF, checked before any engine query. The wrapper SHALL NOT mount the shared host `CODEX_HOME`, and a simultaneous nonempty host `CODEX_HOME` SHALL fail. With a host sandbox root active, setup SHALL propose `<host_root>/hull-jade/state`.

#### Scenario: Fresh isolated profile
- **WHEN** a dedicated state directory is selected and host `CODEX_HOME` is unset or empty
- **THEN** the container uses `HOME=/hull-home` and `CODEX_HOME=/hull-home/.codex`, with state persisted under the selected directory
- **AND** no shared host Codex state is mounted or imported

#### Scenario: Conflicting state controls
- **WHEN** dedicated state and a nonempty host `CODEX_HOME` are both selected
- **THEN** startup fails before image operations with instructions to select one state mode

#### Scenario: Relative state directory
- **WHEN** `HULL_JADE_STATE_DIR` is relative or contains a colon, CR or LF
- **THEN** the launch stops before any engine query and names the setting

#### Scenario: Isolated paths escape the home
- **WHEN** `.codex` or the CA mount parent inside the isolated home resolves outside it through a symlink
- **THEN** startup fails before image operations and nothing is created outside the home

#### Scenario: Qualification uses isolated state
- **WHEN** `--hull-qualify` runs its phases
- **THEN** each phase uses its own disposable isolated state home and never reads or writes the user's `CODEX_HOME`

#### Scenario: Podman Machine isolated state persists on host
- **WHEN** isolated state is selected during setup through the macOS or Windows entry
- **THEN** the default isolated state directory is `<host_root>/hull-jade/state` under the host's `~/.config/hull/`
- **AND** its contents persist on the host if the Podman Machine is later recreated

### Requirement: Isolated home privacy
The wrapper SHALL create the isolated home, its `.codex` directory and the CA mount parent privately, resolve the physical path, and require caller ownership and read/write/search access on each. It SHALL reject group/other bits except strictly inside a Windows host-NTFS-ACL-verified sandbox root on confirmed `drvfs`/`9p`. Every child SHALL stay inside the home, and existing permissions SHALL NOT be repaired.

#### Scenario: Unsafe isolated home
- **WHEN** the isolated home or its existing `.codex` directory belongs to another user, grants group/other access on a POSIX-checked filesystem, or is inaccessible
- **THEN** startup fails naming the directory without launching Codex or altering existing permissions

#### Scenario: Unsafe CA mount parent
- **WHEN** host CA trust is enabled and the CA mount parent in the isolated home grants group/other access
- **THEN** startup fails before image operations naming that path

#### Scenario: Private isolated home created
- **WHEN** `HULL_JADE_STATE_DIR` does not exist on a filesystem enforcing Unix permissions
- **THEN** the wrapper creates the directory and `.codex` with mode `0700` and verifies them before image operations

#### Scenario: Windows host-verified isolated home on drvfs
- **WHEN** the Windows entry verified `%USERPROFILE%\.config\hull` with user-only NTFS ACLs and the selected isolated home resolves strictly inside it on confirmed `drvfs`/`9p`
- **THEN** the wrapper accepts the accessible non-symlink home and `.codex` child without requiring POSIX `0700` bits on `drvfs`
- **AND** paths outside the verified root remain subject to POSIX privacy checks

### Requirement: Engine default secrets mount is masked
Every Codex and shell container SHALL be created with an empty read-only tmpfs at `/run/secrets`, in every network mode and with or without a session container engine. An engine default mount there, such as RHEL subscription secrets from `mounts.conf`, SHALL then be neither visible nor writable. No host configuration change SHALL be required.

#### Scenario: Host with a default secrets mount
- **WHEN** the engine's `mounts.conf` maps `/usr/share/rhel/secrets` to `/run/secrets`
- **THEN** the session has exactly one mount at `/run/secrets`, an empty tmpfs mounted read-only
- **AND** no host subscription file is readable inside the session

#### Scenario: Host without a default secrets mount
- **WHEN** the engine adds no mount at `/run/secrets`
- **THEN** the session still has the empty read-only tmpfs there and behaves as before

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

### Requirement: Isolated state does not overlap the workspace
The wrapper SHALL refuse an isolated state directory that is the workspace mount, contains it, or lies inside it, comparing resolved physical paths. The check SHALL run before image or engine operations, on direct and managed launches, and in worktree mode SHALL use the parent directory that is mounted.

#### Scenario: State directory inside the workspace
- **WHEN** `HULL_JADE_STATE_DIR` names the workspace or a directory below it
- **THEN** startup fails before engine operations, naming the state directory

#### Scenario: State directory containing the workspace
- **WHEN** the workspace lies below the selected state directory
- **THEN** startup fails with the same error

#### Scenario: Symlinked state directory
- **WHEN** the selected state path is a symlink that resolves inside the workspace
- **THEN** startup fails with the same error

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

### Requirement: Only the systemd cgroup manager delegates controllers
A reported cgroup v2 controller SHALL count as delegated only when the verified rootless engine also reports the `systemd` cgroup manager. With `cgroupfs` or any other manager, no controller SHALL count as delegated, whatever the engine reports. An unverifiable cgroup manager response SHALL stop startup before image operations.

#### Scenario: cgroupfs engine reporting every controller
- **WHEN** a session starts on a rootless engine with the `cgroupfs` manager that reports `cpu`, `memory` and `pids`
- **THEN** the container is created without memory, CPU or cgroup process limits
- **AND** the session prints notices that the memory and CPU budgets are not enforced, naming the `cgroupfs` cgroup manager
- **AND** the process budget follows the process rlimit fallback

#### Scenario: systemd engine
- **WHEN** a session starts on a rootless engine with the `systemd` manager that reports `cpu`, `memory` and `pids`
- **THEN** the memory, CPU and cgroup process limits are applied as before

#### Scenario: Unverifiable cgroup manager
- **WHEN** the engine's cgroup manager response is empty, malformed or has more than one record
- **THEN** the wrapper exits non-zero before image operations or container creation

### Requirement: Process budget falls back to the process rlimit
When the verified engine does not delegate the `pids` controller and the engine host counts the process rlimit per container, the agent container's first process SHALL set its soft and hard process rlimit to the selected process budget before the container's program runs. The engine SHALL apply no process rlimit for the budget: one applied at creation counts every container of the user. Otherwise the process budget SHALL stay unenforced. Memory and CPU SHALL have no fallback.

#### Scenario: Process controller missing on a per-container host
- **WHEN** a session starts with the default budgets on an engine delegating `cpu` and `memory` but not `pids`, on a host that counts the process rlimit per container
- **THEN** the container's first process sets a soft and hard process rlimit of 1024 before the application, or the guard in restricted modes, runs
- **AND** the container is created without a cgroup process limit and without a process rlimit requested from the engine
- **AND** the memory and CPU limits are applied as before

#### Scenario: Process controller delegated
- **WHEN** the engine delegates the `pids` controller
- **THEN** the process budget is enforced only by the cgroup process limit
- **AND** the wrapper sets no process rlimit

#### Scenario: Per-container counting not established
- **WHEN** the engine does not delegate `pids` and the host is not known to count the process rlimit per container
- **THEN** the wrapper requests neither a cgroup process limit nor a process rlimit for the container
- **AND** the session continues with a notice that names the unenforced process budget and why the fallback was not applied

#### Scenario: Memory controller missing
- **WHEN** the engine does not delegate the `memory` controller
- **THEN** the memory budget stays unenforced and no substitute memory limit is set

#### Scenario: The session cannot raise its process rlimit
- **WHEN** a process in a session on the fallback tries to raise its soft or hard process rlimit above the selected budget
- **THEN** the attempt fails, because the session has no capabilities and no-new-privileges is set

#### Scenario: Concurrent sessions have independent limits
- **WHEN** two sessions on the fallback run at the same time and the first holds processes up to its limit
- **THEN** the second session can still create processes up to its own limit

#### Scenario: Other containers do not consume the session's budget
- **WHEN** other containers of the same user, such as proxies, engines or their nested containers, together hold more processes than the session's budget
- **THEN** the session starts, and can create processes up to its own budget

#### Scenario: The limit cannot be set
- **WHEN** the container's first process cannot set the process rlimit to the selected budget
- **THEN** the container stops before the application or the guard runs, and the launch exits non-zero

### Requirement: Process rlimit fallback is verified
When the process budget uses the rlimit fallback, each launch SHALL require the created agent container to start with the step that sets the selected budget, and to carry no process rlimit requested by the wrapper. Setup smoke and restricted qualification SHALL measure the effective limit inside the agent container. A mismatch SHALL stop startup or setup with an actionable diagnostic, without a retry using weaker limits.

#### Scenario: Engine drops the process rlimit
- **WHEN** the created container does not start with the step that sets the selected budget, for example because the engine dropped or replaced its entry command, or the step sets another value, or the container carries a process rlimit requested by the wrapper
- **THEN** the wrapper removes only its own container and exits non-zero before the application starts
- **AND** the diagnostic names the process rlimit fallback

#### Scenario: Effective rlimit is measured
- **WHEN** setup smoke or the restricted qualification probe runs inside an agent container on the fallback
- **THEN** it reads the effective soft and hard process rlimit and requires both to equal the selected budget
- **AND** it requires the cgroup process interface to be absent or unlimited

### Requirement: Sessions drop all capabilities and privilege gains
Every Codex and shell container SHALL drop all Linux capabilities and enable container-level no-new-privileges, in all network modes, independently of `HULL_JADE_YOLO`, and when the session has a container engine. The wrapper SHALL NOT add a capability back or disable no-new-privileges to resolve an incompatibility, including one affecting an optional tool from the toolchain library; such a limitation SHALL be documented instead.

#### Scenario: Codex or shell session starts
- **WHEN** a Codex or shell session starts, with or without a session container engine
- **THEN** its container has zero inheritable, permitted, effective, bounding and ambient capabilities and no-new-privileges set
- **AND** Codex, Bash and Git run with caller-owned persistence

#### Scenario: Codex command sandbox works without capabilities
- **WHEN** Codex runs a command through its own Linux sandbox inside the session
- **THEN** the command executes without capabilities in the container and without disabling no-new-privileges
- **AND** if the sandbox cannot work, the wrapper adds no capability and the limitation and the required Codex sandbox configuration are recorded in the validation record

#### Scenario: Engine client works without capabilities
- **WHEN** a session with a container engine runs `podman info` and creates a child container through its `CONTAINER_HOST`
- **THEN** the client succeeds without capabilities in the session container
- **AND** the documentation states the engine container's own hardening exceptions

#### Scenario: Incompatible optional tool is documented, not re-privileged
- **WHEN** an optional tool from the toolchain library fails only because capabilities or privilege gains are unavailable
- **THEN** the wrapper adds no capability and does not disable no-new-privileges
- **AND** the limitation is recorded in the validation record

### Requirement: Sessions receive no Podman socket
No Podman API socket SHALL be mounted into a Codex or shell session, in any network mode and with any state, YOLO or worktree setting. A session's Podman command SHALL reach only the session's own container engine, and only when the session has one.

#### Scenario: Session without library images
- **WHEN** a session starts while the toolchain library holds no image
- **THEN** `/run/podman/podman.sock` is absent and `CONTAINER_HOST` and `DOCKER_HOST` are unset

#### Scenario: Session with library images
- **WHEN** a session starts while the toolchain library holds an image
- **THEN** `CONTAINER_HOST` names the session's engine at `tcp://127.0.0.1:2375`, and no host Podman socket is mounted
- **AND** a host path outside the session's mounts stays inaccessible, also through containers started by the engine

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
