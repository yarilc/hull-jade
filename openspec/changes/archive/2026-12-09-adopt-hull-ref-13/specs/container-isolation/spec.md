## MODIFIED Requirements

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

## ADDED Requirements

### Requirement: Ephemeral home disables image copy-up
When a session mounts an ephemeral home tmpfs in shared-state or read-only-state mode, the mount SHALL disable image copy-up (`notmpcopyup`) so the ephemeral home starts empty and never inherits files, caches, or root-owned directories from the image layer below nested state mounts.

#### Scenario: Ephemeral home does not copy image-layer files
- **WHEN** a session starts in shared-state or read-only-state mode with an ephemeral home tmpfs and a nested mount below `/hull-home` (such as `/hull-home/.config/<dir>`)
- **THEN** the ephemeral home tmpfs is mounted with `notmpcopyup` and starts without image-layer content
- **AND** the runtime creates intermediate mount-point directories traversable by the non-root caller so the nested mount remains accessible
