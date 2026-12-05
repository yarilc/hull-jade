# Spec Delta

## MODIFIED Requirements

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
- **THEN** they learn that an unset `HULL_JADE_NETWORK` selects provider, that `unrestricted` must be chosen explicitly, and that restricted modes need `--hull-qualify` first

### Requirement: Case-insensitive YOLO environment values
The wrapper SHALL parse `HULL_JADE_YOLO` case-insensitively. Values `1`, `true`, and `yes` SHALL enable wrapper-added YOLO; unset, empty, `0`, `false`, and `no` SHALL disable it. Other values SHALL fail before image operations or startup. Shell mode SHALL validate the value without adding Codex arguments. Help and README SHALL document the accepted values.

#### Scenario: Mixed-case enabled values
- **WHEN** a Codex invocation sets `HULL_JADE_YOLO` to `TrUe`, `YeS`, or another capitalization of an enabled word
- **THEN** the wrapper adds `--yolo` before the unchanged user arguments, retaining their order and boundaries

#### Scenario: Mixed-case disabled values
- **WHEN** `HULL_JADE_YOLO` is unset, empty, `0`, or any capitalization of `false` or `no`
- **THEN** the wrapper does not add `--yolo`
- **AND** explicit native arguments and saved settings retain their existing behavior

#### Scenario: Invalid values
- **WHEN** `HULL_JADE_YOLO` is an unsupported value such as `enabled`, `2`, or a boolean word surrounded by spaces
- **THEN** the wrapper fails with accepted-value guidance before image inspection, building, or session creation

#### Scenario: Shell-mode compatibility
- **WHEN** shell mode receives any valid case-insensitive YOLO value
- **THEN** Bash starts without wrapper-added Codex arguments
- **AND** invalid values remain errors in shell mode

#### Scenario: Exact Podman opt-in remains independent
- **WHEN** a valid mixed-case YOLO value is combined with `HULL_JADE_PODMAN` equal to `1`, `TrUe`, or `YeS`
- **THEN** only exactly `1` stops the launch as a leftover delegation opt-in, independently of the YOLO value, and the other values are ignored
- **AND** YOLO normalization does not change workspace mounts or the read-only image filesystem

### Requirement: Optional session lifetime limit
`HULL_JADE_RUN_TIMEOUT` SHALL set the native engine lifetime of the session container in whole seconds. When it is unset, empty or `0`, no lifetime limit SHALL apply. Any other value that is not a positive decimal integer of at most ten digits SHALL fail with status 1 before engine queries. The limit SHALL be independent of the wrapper's interruption and cleanup deadlines.

#### Scenario: Lifetime disabled by default
- **WHEN** `HULL_JADE_RUN_TIMEOUT` is unset
- **THEN** the session container is created without a lifetime limit

#### Scenario: Lifetime expires
- **WHEN** `HULL_JADE_RUN_TIMEOUT=60` is set and the application is still running after 60 seconds
- **THEN** the engine stops the session container
- **AND** the wrapper prints a stderr notice that the session lifetime limit was reached
- **AND** the wrapper exits with the engine client's status and removes only its owned container

#### Scenario: Session ends before the limit
- **WHEN** the application exits before the limit
- **THEN** the wrapper propagates the application exit status unchanged and prints no lifetime notice

#### Scenario: Invalid lifetime value
- **WHEN** `HULL_JADE_RUN_TIMEOUT` is negative, fractional or non-numeric
- **THEN** the wrapper exits with status 1 and names the variable before any engine query or state creation

### Requirement: Explicit network mode admission
Ordinary Codex and shell launches SHALL use the effective `HULL_JADE_NETWORK`, explicit or from the managed launcher. An unset or empty mode SHALL select `provider`. A provider launch without its protected installation or provider settings SHALL exit with status 1 and a `setup required:` message. The message SHALL name `--hull-setup` and the explicit-mode alternative. The refusal SHALL come before engine queries, state creation or image operations. It SHALL NOT prompt, run setup or start an application. Help, setup and `--hull-qualify` keep their own checks.

#### Scenario: Existing invocation without a mode
- **WHEN** a user runs `hull-jade.sh` with no `HULL_JADE_NETWORK` and no provider settings, interactively or with redirected input
- **THEN** it exits with status 1 and the setup-required message before any engine call, without application output, state or runtime resources
- **AND** the message names `bash <wrapper> --hull-setup` and states that an operator can set `HULL_JADE_NETWORK` explicitly

#### Scenario: Empty mode with provider settings
- **WHEN** `HULL_JADE_NETWORK` is empty and the provider settings select a protected installation
- **THEN** the launch runs in provider mode

#### Scenario: Help without a mode
- **WHEN** `--hull-help` runs with no mode
- **THEN** help succeeds without engine calls or state side effects

#### Scenario: Options and other settings do not imply setup
- **WHEN** an unconfigured launch uses shell, build, worktree or YOLO, `HULL_JADE_MAINTENANCE=1`, or state, image, endpoint, policy or delegation settings
- **THEN** it receives the same setup-required refusal
- **AND** files in the current directory never admit the launch

### Requirement: Restricted launches require current local qualification
Before ordinary offline, mirror or provider execution, the wrapper SHALL validate a protected successful qualification report matching the effective launch inputs and current Linux boot, using the resolved mode including Codex's provider default. A protected managed launch SHALL run the fixed gate if matching evidence is absent. Direct manual launches without evidence SHALL stop with qualification guidance. Per-launch enforcement checks remain mandatory, and unrestricted launches and help skip it.

#### Scenario: Changed environment or artifacts
- **WHEN** a managed restricted launch has a different eligible boot, engine, code, launcher core or agent part, image, mode, profile, policy or hardening identity
- **THEN** the bootstrap runs the credential-free gate using the effective identity and starts Codex only after it succeeds
- **AND** the current report identifies what actually passed

#### Scenario: Default mode is qualified as provider
- **WHEN** `HULL_JADE_NETWORK` is unset and the provider settings are present
- **THEN** the launcher and every Python helper check or qualify the provider report for the active OpenAI profile

#### Scenario: Matching evidence
- **WHEN** a trusted complete report matches the effective restricted workflow and all per-launch checks pass
- **THEN** Codex starts with its existing argument, stdin, terminal and exit-status semantics
- **AND** a locally qualified combination without release acceptance is visibly identified as not release-measured

#### Scenario: Explicit qualification operation
- **WHEN** the operator runs `--hull-qualify` without a current report
- **THEN** only the protected gate fixtures run through normal confinement and resource preparation
- **AND** no supplied application command or writable fixture can execute through the report-check exception

#### Scenario: No matching report for a direct manual launch
- **WHEN** an operator starts a manually prepared restricted installation with no current report outside the managed bootstrap
- **THEN** ordinary restricted startup fails before application execution and requests `--hull-qualify`
- **AND** changing environment variables never suppresses that failure

#### Scenario: Missing prerequisites or unsafe evidence
- **WHEN** required prepared assets are missing or ineligible, the qualification report path is unsafe, or an existing report for the current identity is invalid
- **THEN** startup fails before application execution with a diagnostic and no unrestricted fallback
- **AND** bootstrap does not repair permissions or replace unsafe evidence

#### Scenario: Gate fails during bootstrap
- **WHEN** a managed restricted launch cannot complete all mandatory gate checks for its effective identity
- **THEN** startup reports the failed qualification, cleans up owned gate resources, and never starts Codex

#### Scenario: Concurrent launches require the same evidence
- **WHEN** two managed launches need new reusable evidence for the same identity in the same release
- **THEN** one runs the gate at a time and the other checks for its successful report before running a gate of its own

#### Scenario: No restricted session is requested
- **WHEN** the operator invokes help, a host management command that starts no session, or an unrestricted session
- **THEN** startup does not run restricted qualification

### Requirement: Qualification binds agent hardening settings
The qualification identity of a restricted installation SHALL include agent capability and no-new-privileges settings, selected memory/CPU/process budgets, enforced agent and proxy budgets determined by delegated engine controllers, each process budget enforcement mechanism (cgroup controller, process rlimit, or none), and session lifetime. Different effective settings SHALL require new qualification evidence before Codex executes.

#### Scenario: Budget changed after qualification
- **WHEN** an installation was qualified with default budgets and the operator launches through the managed command with `HULL_JADE_PIDS_LIMIT=1024`
- **THEN** the managed bootstrap qualifies the effective 1024-process budget and starts Codex only after qualification succeeds

#### Scenario: Matching settings
- **WHEN** the operator qualifies and launches with the same budgets and lifetime
- **THEN** the qualification check accepts the report

#### Scenario: Controller delegation changed after qualification
- **WHEN** an installation was qualified while `cpu` was not delegated and the engine later delegates `cpu`
- **THEN** the previous report does not qualify the new enforcement configuration and startup requires a new successful gate

#### Scenario: Process budget mechanism changed after qualification
- **WHEN** an installation was qualified with the agent process budget on the process rlimit fallback and the engine later delegates `pids`
- **THEN** the previous report does not qualify the new enforcement configuration and startup requires a new successful gate

#### Scenario: Direct manual launch with changed budget
- **WHEN** an operator starts a direct manual restricted launch outside managed bootstrap with `HULL_JADE_PIDS_LIMIT=1024`
- **THEN** the qualification check reports mismatched evidence and Codex does not start

### Requirement: Extra variables forwarded by name
`HULL_JADE_ENV_VARS` SHALL list host variable names, separated by whitespace, to forward into the session by name, never by value. An invalid name SHALL stop the launch before any engine or state operation. Unset or empty variables SHALL NOT be forwarded. Reserved names SHALL be skipped with one notice each.

#### Scenario: Listed variable reaches the session
- **WHEN** `HULL_JADE_ENV_VARS="GH_TOKEN"` is set and `GH_TOKEN` has a value
- **THEN** the session receives `GH_TOKEN` by name and the value is absent from engine arguments

#### Scenario: Names reserved by mode
- **WHEN** the list names a variable the launcher or agent part sets, a proxy or CA setting in a restricted mode, or `OPENAI_API_KEY` in a provider session using the `openai-account` profile
- **THEN** that name is skipped with a notice and the session starts

#### Scenario: Invalid name
- **WHEN** the list contains a name such as `1BAD`
- **THEN** the launch stops before any engine query

### Requirement: Shell mode passes its arguments
`--hull-shell` SHALL start `/bin/bash` with the remaining arguments in every network mode. It SHALL never add Codex arguments, the approval bypass or the protected `-c` overrides.

#### Scenario: Shell command
- **WHEN** `--hull-shell -c "echo ok"` runs in offline, mirror, provider or unrestricted mode
- **THEN** Bash runs `-c` and `echo ok` as two arguments and prints `ok`

### Requirement: First-user setup guidance
The `README.md` Quick Start, wrapper help and setup guidance SHALL name `--hull-setup` (`--hull-install` on Windows) as the first step for new users and show the managed command. `docs/linux.md` SHALL explain the explicit operator alternative. `README.md` SHALL state that provider is the setup default, and its Codex notes SHALL state that offline sessions cannot reach the OpenAI API.

#### Scenario: User follows first-run guidance
- **WHEN** a new user reads the help or `README.md`
- **THEN** they find how to run setup and then use its managed command
- **AND** they learn that offline cannot reach the OpenAI API and that no unrestricted fallback is automatic

#### Scenario: Operator chooses a mode explicitly
- **WHEN** an operator reads the network modes in `README.md` and the direct launches in `docs/linux.md`
- **THEN** they explain that `HULL_JADE_NETWORK` selects offline, mirror, provider or unrestricted, that builds need `HULL_JADE_MAINTENANCE=1`, and that selecting a mode does not prove restricted readiness

### Requirement: Verified launch engine
Before image inspection, building, or session startup, the wrapper SHALL verify that the engine used for those operations reports Linux and rootless operation explicitly. Query failure, rootful operation, or missing or unexpected fields SHALL fail with an actionable error. This requirement SHALL apply independently of YOLO, shell mode, and `--hull-build`; wrapper help SHALL require no engine query.

#### Scenario: Rootless engine without a Podman API socket
- **WHEN** local Podman reports a Linux rootless engine
- **THEN** startup can proceed without requiring or exposing any Podman API socket

#### Scenario: Invalid launch engine
- **WHEN** launch-engine information fails or reports rootful, non-Linux, missing, or unexpected required fields
- **THEN** the wrapper exits nonzero before image inspection, building, or session startup

### Requirement: Leftover delegation opt-in is refused
An exact `HULL_JADE_PODMAN=1` in the launch environment SHALL stop every session launch and build-only operation, in every network mode, before any engine query or image operation. The diagnostic SHALL state that host Podman delegation was removed. It SHALL direct the operator to add needed images as toolchains and to unset the variable. Other values of the variable, and the former socket override, SHALL be ignored.

#### Scenario: Unrestricted launch with the old opt-in
- **WHEN** an operator starts an unrestricted session with `HULL_JADE_PODMAN=1`
- **THEN** the wrapper exits nonzero before querying an engine, names the variable, and points to image toolchains and `docs/toolchains.md`

#### Scenario: Other values
- **WHEN** `HULL_JADE_PODMAN` is empty or `0`, or `HULL_JADE_PODMAN_SOCKET` is set
- **THEN** the launch proceeds as if the variables were unset, and no Podman socket is mounted

#### Scenario: Help and toolchain commands
- **WHEN** `--hull-help` or `--hull-toolchain list` runs with `HULL_JADE_PODMAN=1`
- **THEN** the command succeeds unchanged
