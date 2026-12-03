## ADDED Requirements

### Requirement: A released name is created once more
When create fails without publishing a container ID and the engine then reports the name absent, the wrapper SHALL create the same name once more within its bounded attempts. A second such failure for that name SHALL be reported with that attempt's diagnostics and status. A name the engine cannot confirm absent, because the lookup timed out or failed, SHALL NOT be retried. A name whose ownership lookup fails SHALL count as released only when a second existence lookup reports it absent.

#### Scenario: Colliding container removed before the lookup
- **WHEN** create fails because another session's container holds the name, and that container is removed before the wrapper's existence lookup
- **THEN** the wrapper creates the same name once more and starts the session, without deleting another container

#### Scenario: Failure unrelated to the name
- **WHEN** create fails for the same name twice without publishing an ID, and the name is absent after each failure
- **THEN** the wrapper has run create exactly twice and reports the second attempt's diagnostics once, with its status

#### Scenario: Name taken again before the retry
- **WHEN** the second create of a released name fails and the name now holds another session's container
- **THEN** the wrapper tries the next numeric name

#### Scenario: Existence lookup fails
- **WHEN** create fails and the existence lookup times out or exits with an engine error
- **THEN** the wrapper reports the create failure with its status after one create

#### Scenario: Name removed between the lookups
- **WHEN** create fails, the existence lookup finds the name, its ownership lookup fails, and a second existence lookup reports the name absent
- **THEN** the wrapper creates the same name once more

## MODIFIED Requirements

### Requirement: Leftover delegation opt-in is refused
An exact `CODEX_CONTAINER_PODMAN=1` in the launch environment SHALL stop every session launch and build-only operation, in every network mode, before any engine query or image operation. The diagnostic SHALL state that host Podman delegation was removed. It SHALL direct the operator to add needed images as toolchains and to unset the variable. Other values of the variable, and the former socket override, SHALL be ignored.

#### Scenario: Unrestricted launch with the old opt-in
- **WHEN** an operator starts an unrestricted session with `CODEX_CONTAINER_PODMAN=1`
- **THEN** the wrapper exits nonzero before querying an engine, names the variable, and points to image toolchains and `docs/toolchains.md`

#### Scenario: Other values
- **WHEN** `CODEX_CONTAINER_PODMAN` is empty or `0`, or `CODEX_CONTAINER_PODMAN_SOCKET` is set
- **THEN** the launch proceeds as if the variables were unset, and no Podman socket is mounted

#### Scenario: Help and toolchain commands
- **WHEN** `--container-help` or `--container-toolchain list` runs with `CODEX_CONTAINER_PODMAN=1`
- **THEN** the command succeeds unchanged

### Requirement: Document session behavior
`docs/linux.md` (linked from `README.md`) SHALL explain that stdin is forwarded, that a terminal is allocated only when stdin and stdout are terminals, and that the wrapper returns the session's exit status. Help SHALL describe nonterminal support, the 20-second shutdown bound and how cleanup failures are reported. `README.md` SHALL show provider as the setup default and state that restricted modes never fall back to `unrestricted`, and `docs/linux.md` SHALL state that direct restricted launches need a current local qualification.

#### Scenario: User discovers nonterminal usage
- **WHEN** a user reads help and `docs/linux.md`
- **THEN** they find terminal selection behavior, stdin forwarding and the returned exit status

#### Scenario: User discovers interrupted creation limits
- **WHEN** a user reads the help
- **THEN** they find the shared 20-second shutdown deadline, with at most 5 seconds for a graceful exit before the owned container is removed
- **AND** they learn that cleanup failures are reported without changing the session or first signal status

#### Scenario: Existing user migrates to explicit modes
- **WHEN** an existing user reads the help, `README.md` or `docs/linux.md`
- **THEN** they learn that an unset `CODEX_CONTAINER_NETWORK` selects provider, that `unrestricted` must be chosen explicitly, and that restricted modes need `--container-qualify` first

### Requirement: First-user setup guidance
The `README.md` Quick Start, wrapper help and setup guidance SHALL name `--container-setup` (`--container-install` on Windows) as the first step for new users and show the managed command. `docs/linux.md` SHALL explain the explicit operator alternative. `README.md` SHALL state that provider is the setup default, and its Codex notes SHALL state that offline sessions cannot reach the OpenAI API.

#### Scenario: User follows first-run guidance
- **WHEN** a new user reads the help or `README.md`
- **THEN** they find how to run setup and then use its managed command
- **AND** they learn that offline cannot reach the OpenAI API and that no unrestricted fallback is automatic

#### Scenario: Operator chooses a mode explicitly
- **WHEN** an operator reads the network modes in `README.md` and the direct launches in `docs/linux.md`
- **THEN** they explain that `CODEX_CONTAINER_NETWORK` selects offline, mirror, provider or unrestricted, that builds need `CODEX_CONTAINER_MAINTENANCE=1`, and that selecting a mode does not prove restricted readiness

### Requirement: Document verification input boundaries
Help and `docs/linux.md` (linked from `README.md`) SHALL explain that an explicit same-host Unix `CONTAINER_HOST` needs an absolute socket path beyond the root directory. `docs/linux.md` SHALL state that named connections, TCP/SSH endpoints and rootful engines are refused.

#### Scenario: Diagnose rejected verification
- **WHEN** a user reads the connection guidance in help or `docs/linux.md`
- **THEN** they find the endpoint constraint and the endpoint kinds the wrapper refuses
