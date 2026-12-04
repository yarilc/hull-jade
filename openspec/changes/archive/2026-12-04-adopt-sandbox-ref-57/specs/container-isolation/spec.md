# Spec Delta

## MODIFIED Requirements

### Requirement: Private persistent state directory
Without `CODEX_CONTAINER_STATE_DIR`, the wrapper SHALL use `${CODEX_HOME:-$HOME/.codex}` on Linux, or `<host_root>/codex-container/config` when a host sandbox root is active without `CODEX_HOME`, mounted read/write at `/codex-home/.codex`. It SHALL create missing directories privately, check ownership and access, and reject group/other bits except strictly inside a Windows host-NTFS-ACL-verified sandbox root on confirmed `drvfs`/`9p`.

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

#### Scenario: Host-backed shared state on a Podman Machine
- **WHEN** a managed macOS or Windows launch has a verified host sandbox root and no `CODEX_HOME` or `CODEX_CONTAINER_STATE_DIR` override
- **THEN** `<host_root>/codex-container/config` is mounted read/write at `/codex-home/.codex`
- **AND** Codex configuration and sign-ins written there remain available after exit and after Podman Machine recreation and setup

#### Scenario: Host-NTFS-ACL-verified Windows sandbox root admitted on drvfs
- **WHEN** the Windows entry verified user-only NTFS ACLs and non-reparse-point safety on `%USERPROFILE%\.config\sandboxes`, forwarded the trusted host sandbox root into WSL, and the selected Codex state path resolves strictly inside that root on a confirmed `drvfs`/`9p` mount
- **THEN** the wrapper accepts the accessible non-symlink directory without requiring POSIX mode bits on `drvfs`
- **AND** native Linux paths, macOS `virtiofs` paths, and `drvfs` paths outside the verified sandbox root still require strict POSIX `0700` permissions

#### Scenario: Help has no state side effects
- **WHEN** `--container-help` is requested with missing or insecure state
- **THEN** help succeeds without creating, validating, or modifying the state directory

#### Scenario: Protected installation outside state
- **WHEN** a restricted session starts and the wrapper checkout, guard, policy or profile lies inside the state directory or the workspace
- **THEN** startup fails before the agent runs

### Requirement: Explicit isolated application home
A nonempty `CODEX_CONTAINER_STATE_DIR` SHALL select a dedicated writable home mounted at `/codex-home`, containing Codex state, caches and other home data, with `CODEX_HOME=/codex-home/.codex`. It SHALL be an absolute path without colon, CR or LF, checked before any engine query. The wrapper SHALL NOT mount the shared host `CODEX_HOME`, and a simultaneous nonempty host `CODEX_HOME` SHALL fail. With a host sandbox root active, setup SHALL propose `<host_root>/codex-container/state`.

#### Scenario: Fresh isolated profile
- **WHEN** a dedicated state directory is selected and host `CODEX_HOME` is unset or empty
- **THEN** the container uses `HOME=/codex-home` and `CODEX_HOME=/codex-home/.codex`, with state persisted under the selected directory
- **AND** no shared host Codex state is mounted or imported

#### Scenario: Podman Machine isolated state persists on host
- **WHEN** isolated state is selected during setup through the macOS or Windows entry
- **THEN** the default isolated state directory is `<host_root>/codex-container/state` under the host's `~/.config/sandboxes/`
- **AND** its contents persist on the host if the Podman Machine is later recreated

#### Scenario: Conflicting state controls
- **WHEN** dedicated state and a nonempty host `CODEX_HOME` are both selected
- **THEN** startup fails before image operations with instructions to select one state mode

#### Scenario: Relative state directory
- **WHEN** `CODEX_CONTAINER_STATE_DIR` is relative or contains a colon, CR or LF
- **THEN** the launch stops before any engine query and names the setting

#### Scenario: Isolated paths escape the home
- **WHEN** `.codex` or the CA mount parent inside the isolated home resolves outside it through a symlink
- **THEN** startup fails before image operations and nothing is created outside the home

#### Scenario: Qualification uses isolated state
- **WHEN** `--container-qualify` runs its phases
- **THEN** each phase uses its own disposable isolated state home and never reads or writes the user's `CODEX_HOME`

### Requirement: Isolated home privacy
The wrapper SHALL create the isolated home, its `.codex` directory and the CA mount parent privately, resolve the physical path, and require caller ownership and read/write/search access on each. It SHALL reject group/other bits except strictly inside a Windows host-NTFS-ACL-verified sandbox root on confirmed `drvfs`/`9p`. Every child SHALL stay inside the home, and existing permissions SHALL NOT be repaired.

#### Scenario: Private isolated home created
- **WHEN** `CODEX_CONTAINER_STATE_DIR` does not exist on a filesystem enforcing Unix permissions
- **THEN** the wrapper creates the directory and `.codex` with mode `0700` and verifies them before image operations

#### Scenario: Unsafe isolated home
- **WHEN** the isolated home or its existing `.codex` directory belongs to another user, grants group/other access on a POSIX-checked filesystem, or is inaccessible
- **THEN** startup fails naming the directory without launching Codex or altering existing permissions

#### Scenario: Unsafe CA mount parent
- **WHEN** host CA trust is enabled and the CA mount parent in the isolated home grants group/other access
- **THEN** startup fails before image operations naming that path

#### Scenario: Windows host-verified isolated home on drvfs
- **WHEN** the Windows entry verified `%USERPROFILE%\.config\sandboxes` with user-only NTFS ACLs and the selected isolated home resolves strictly inside it on confirmed `drvfs`/`9p`
- **THEN** the wrapper accepts the accessible non-symlink home and `.codex` child without requiring POSIX `0700` bits on `drvfs`
- **AND** paths outside the verified root remain subject to POSIX privacy checks

### Requirement: Read-only state
`CODEX_CONTAINER_READONLY_STATE`, a boolean (`1`, `true`, `yes`; empty, `0`, `false`, `no`), SHALL mount the configuration directory read-only at `/codex-home/.codex` below the ephemeral home, taken from the selected shared state (including `<host_root>/codex-container/config` when active) or from the isolated home. That directory SHALL already exist and be accessible; the launcher SHALL NOT create it, check its owner or privacy, or pass it as writable, and SHALL NOT mount the isolated home itself.

#### Scenario: Read-only shared state
- **WHEN** `CODEX_CONTAINER_READONLY_STATE=1` is set and `~/.codex` exists
- **THEN** the session sees `/codex-home/.codex` read-only and writes there fail

#### Scenario: Read-only host-backed state on a Podman Machine
- **WHEN** `CODEX_CONTAINER_READONLY_STATE=1` is set on a managed macOS or Windows launch with `<host_root>` active and `<host_root>/codex-container/config` exists
- **THEN** `<host_root>/codex-container/config` is mounted read-only at `/codex-home/.codex` and writes there fail
- **AND** the wrapper does not create missing state directories or treat the directory as writable

#### Scenario: Missing state
- **WHEN** read-only state is selected and the configuration directory does not exist
- **THEN** the launch stops before the engine and names the missing directory

#### Scenario: Inaccessible read-only state
- **WHEN** read-only state is selected and the configuration directory exists but the caller cannot enter it
- **THEN** the launch stops before image operations with a prefixed error naming that directory, without a shell error
