# container-session Specification

## Purpose

Provide reliable container sessions under concurrent starts, redirected input, application failures, and caller interruptions while restricting cleanup to the invocation's own container.

## Requirements

### Requirement: Allocate directory-based names from all containers

The wrapper SHALL derive the name prefix from the physical launch directory using its existing sanitization and fallback. It SHALL list running and stopped containers successfully before selecting the next index. Matching suffixes of one to nine decimal digits SHALL be interpreted in base ten; all other suffixes SHALL be ignored.

#### Scenario: Stopped containers and leading zeroes
- **WHEN** matching names include a stopped `project-08` and a running `project-2`
- **THEN** the first candidate is `project-9`

#### Scenario: Ignore invalid suffixes
- **WHEN** the listing contains unrelated prefixes, nonnumeric suffixes, or suffixes longer than nine digits
- **THEN** those names do not affect the initial index and do not cause arithmetic errors

#### Scenario: No matching names
- **WHEN** no supported numeric suffix matches the sanitized prefix
- **THEN** the first candidate uses index zero

#### Scenario: Listing fails
- **WHEN** container enumeration fails
- **THEN** the wrapper exits nonzero with an actionable error without creating or starting a session

### Requirement: Reserve session names atomically

The wrapper SHALL reserve each candidate atomically before starting the application. It SHALL attempt at most 20 candidates, increasing the index only for a confirmed name collision. Other creation or collision-verification errors SHALL stop startup with a diagnostic. Existing containers SHALL NOT be replaced or removed to obtain a name.

#### Scenario: Concurrent starts
- **WHEN** two invocations select the same available candidate and both can reach the engine
- **THEN** at most one reserves that candidate and the other can retry the next index
- **AND** each successful invocation starts only its own reserved container

#### Scenario: Exhaust collision retries
- **WHEN** all 20 creation attempts encounter confirmed name collisions
- **THEN** startup fails with an actionable exhaustion error and no existing container is removed

#### Scenario: Failure is not a collision
- **WHEN** creation fails and the engine confirms that the candidate name does not exist
- **THEN** the wrapper reports the creation failure without retrying another name

#### Scenario: Collision cannot be verified
- **WHEN** checking the candidate after a creation failure itself encounters an engine error
- **THEN** the wrapper fails without treating that error as a confirmed collision

### Requirement: Restrict cleanup to the owned container

After creation, the wrapper SHALL retain the identity of its container and attempt its removal on normal exit, startup failure, or handled interruption. Cleanup SHALL be safe to repeat and SHALL NOT target containers by a reusable name alone. Failure to clean up SHALL be reported without replacing the primary exit status.

#### Scenario: Unrelated container survives cleanup
- **WHEN** the invocation exits while other containers share its name prefix
- **THEN** only the container created by this invocation is eligible for removal

#### Scenario: Container already removed
- **WHEN** the owned container has already disappeared before cleanup
- **THEN** cleanup completes without changing the primary exit status or removing another container

#### Scenario: Interrupted creation completes
- **WHEN** TERM, INT, or HUP arrives during creation and the reachable engine completes that creation within the bounded reconciliation period
- **THEN** the wrapper retains the created identity and attempts bounded cleanup of that container without starting its application

#### Scenario: Cleanup fails
- **WHEN** the engine rejects removal of the owned container
- **THEN** the wrapper reports the cleanup failure and owned identity while preserving the primary exit status

### Requirement: Forward handled signals with bounded shutdown
For Codex and shell sessions, the wrapper SHALL handle TERM, INT and HUP by starting shutdown at once and forwarding the signal to its running container. Shutdown SHALL finish within one 20-second deadline shared by the container, proxy containers, transport endpoints and local clients. It SHALL allow at most five seconds of graceful exit before forced removal of the owned container. Each shutdown engine call SHALL be bounded within the deadline. Handled interruptions SHALL return 143, 130 and 129.

#### Scenario: Signal reaches the container
- **WHEN** the caller sends TERM, INT or HUP to the wrapper during attachment
- **THEN** the signal is forwarded once to the owned container and the wrapper returns the defined interruption status

#### Scenario: Application ignores the signal
- **WHEN** the owned application does not exit within five seconds after a handled interruption
- **THEN** the wrapper attempts forced removal and returns within the 20-second deadline

#### Scenario: Signal before a container exists
- **WHEN** a handled interruption occurs before successful reservation
- **THEN** the wrapper does not start an application or signal or remove any unrelated container

#### Scenario: Repeated signals do not extend shutdown
- **WHEN** further TERM, INT or HUP signals arrive after shutdown has started
- **THEN** they do not restart the deadline, and the first signal determines the exit status

### Requirement: Preserve session exit status

For an uninterrupted attached session, the wrapper SHALL return the application exit status, including 125. A session or attach failure SHALL NOT trigger name allocation retries or a second application execution. Cleanup SHALL preserve the status selected for the session or interruption.

#### Scenario: Application exits with 125
- **WHEN** the successfully started application exits with status 125
- **THEN** the wrapper returns 125, attempts owned cleanup, and does not create another container

#### Scenario: Attachment fails
- **WHEN** attachment or startup fails after successful reservation
- **THEN** the wrapper exits nonzero and attempts owned cleanup without creating a replacement session

### Requirement: Select terminal mode from caller streams

In Codex and shell modes the wrapper SHALL request a TTY if and only if both stdin and stdout are terminals. It SHALL forward stdin through attachment when either stream is redirected, preserve output and application arguments, and avoid requiring a terminal for commands that support nonterminal execution.

#### Scenario: Interactive terminal
- **WHEN** stdin and stdout are terminals
- **THEN** the session receives a TTY and interactive input remains available

#### Scenario: Redirected streams
- **WHEN** stdin is a pipe or file, stdout is redirected, or both are redirected
- **THEN** no TTY is requested and supplied stdin remains available to the application

#### Scenario: End of redirected input
- **WHEN** a nonterminal application reads redirected stdin to end of file
- **THEN** it observes that input and EOF without the wrapper substituting an empty input stream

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

### Requirement: Bound interrupted container creation
For Codex and shell modes, a TERM, INT or HUP during creation SHALL start shutdown at once, within the shared 20-second deadline. The wrapper SHALL cancel the creation client and recover the owned container from the validated creation record, the create output, then the ownership label. It SHALL remove only that container. The first signal SHALL select status 143, 130 or 129. The wrapper SHALL NOT start the application after interruption and SHALL report unresolved creation when no verified owned ID can be recovered.

#### Scenario: Creation never completes before publishing an ID
- **WHEN** a handled signal interrupts a creation client that never completes or publishes an owned ID
- **THEN** the wrapper cancels the client and returns the selected interruption status within the deadline, without starting an application or removing any unrelated container
- **AND** it reports that creation is unresolved when no owned container can be found by its label

#### Scenario: Creation stalls after publishing an owned ID
- **WHEN** a handled signal interrupts a creation client that has published a valid owned ID but never completes
- **THEN** the wrapper attempts bounded removal using only that full ID and returns the interruption status without starting the application

#### Scenario: ID appears during cancellation
- **WHEN** the creation client publishes its owned ID while being cancelled
- **THEN** the wrapper recovers that ID before discarding the private creation record and attempts bounded owned cleanup
- **AND** it preserves the interruption status even if the client exits unsuccessfully

#### Scenario: Repeated signals do not renew shutdown
- **WHEN** further TERM, INT or HUP signals arrive after an interruption during creation
- **THEN** the first interruption status remains selected and the deadline is not restarted

#### Scenario: Invalid identity cannot authorize removal
- **WHEN** interrupted creation leaves an empty, malformed, multi-record or NUL-containing creation record and no verified owned ID
- **THEN** the wrapper does not remove a container by its candidate name or adopt another container with that name
- **AND** it preserves the interruption status

#### Scenario: Cleanup fails or stalls after creation cancellation
- **WHEN** removal of the recovered owned container fails or never completes
- **THEN** the wrapper bounds the removal attempt, reports failure and the owned ID, and preserves the interruption status

#### Scenario: Client cannot be reaped within its limit
- **WHEN** a cancelled local creation client cannot be confirmed terminated within the shutdown deadline
- **THEN** the wrapper reports the client handling failure and does not wait indefinitely
- **AND** it attempts bounded cleanup of any verified owned ID and preserves the interruption status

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

### Requirement: Name collisions are confirmed by ownership
When container creation fails without returning an ID and a container with the candidate name exists, the wrapper SHALL treat it as another session's container only when its session ownership label differs from this session's token. A container carrying this session's label SHALL be reconciled and removed as this session's own, never skipped.

#### Scenario: Another session holds the name
- **WHEN** creation fails, no ID was returned, and the existing container with that name carries another session's label
- **THEN** the wrapper retries the next numeric name without touching that container

#### Scenario: The engine created this session's container
- **WHEN** creation fails without returning an ID, and the container with that name carries this session's label
- **THEN** the wrapper reports the original creation failure, does not retry, and removes that container during bounded cleanup

### Requirement: Interrupted creation is recovered by ownership label
When creation is interrupted or fails and no valid ID was published, cleanup SHALL look up containers carrying this session's ownership label, within the shutdown budget, and remove the one it confirms as owned. It SHALL report unresolved creation only when that lookup fails or finds no confirmed owned container.

#### Scenario: Engine created the container before the client was cancelled
- **WHEN** a handled signal interrupts creation, the client publishes no ID, and the engine has created this session's container
- **THEN** cleanup finds it by the session label, confirms the label, removes it, and the wrapper returns the interruption status

#### Scenario: Nothing was created
- **WHEN** creation is interrupted and no container carries this session's label
- **THEN** the wrapper removes nothing and returns the interruption status

#### Scenario: Lookup unavailable
- **WHEN** the label lookup fails or times out
- **THEN** the wrapper reports that creation is unresolved and that engine inspection is required, without removing any container

### Requirement: Session environment is fixed by the launcher
Every Codex and shell session SHALL receive `TERM`, `COLORTERM`, `LANG` and `LC_ALL` when the host sets them, and SHALL set `USER` to the caller's name and `EDITOR` and `VISUAL` to `nano`. Unrestricted sessions SHALL also forward the host proxy variables in both cases. Restricted sessions SHALL NOT forward proxy variables. No session SHALL receive a credential except as the network-egress credential rules allow.

#### Scenario: Unrestricted environment
- **WHEN** an unrestricted session starts with `TERM`, `LANG` and `HTTPS_PROXY` set on the host
- **THEN** the session receives `TERM`, `LANG` and `HTTPS_PROXY`, `USER` with the caller's name, and `EDITOR=nano`

#### Scenario: Restricted environment
- **WHEN** an offline, mirror or provider session starts with `HTTPS_PROXY` set on the host
- **THEN** the session receives `TERM` when set, `USER` and `EDITOR=nano`, but not the host `HTTPS_PROXY`

### Requirement: Shell mode passes its arguments
`--hull-shell` SHALL start `/bin/bash` with the remaining arguments in every network mode. It SHALL never add Codex arguments, the approval bypass or the protected `-c` overrides.

#### Scenario: Shell command
- **WHEN** `--hull-shell -c "echo ok"` runs in offline, mirror, provider or unrestricted mode
- **THEN** Bash runs `-c` and `echo ok` as two arguments and prints `ok`

### Requirement: Session name and init process
Each create attempt SHALL set `CONTAINER_NAME` to the reserved container name and run with stdin from `/dev/null`. Unrestricted sessions SHALL run with `--init`. A failed create whose name holds this session's own container SHALL never count as a collision: that container SHALL be removed, or reported as unresolved.

#### Scenario: Session name inside the container
- **WHEN** an unrestricted session starts as `<prefix>-3`
- **THEN** it runs with `--init` and `CONTAINER_NAME=<prefix>-3`

#### Scenario: Own container behind a failed create
- **WHEN** create fails without publishing an ID and the engine reports this session's ownership label for the name
- **THEN** the wrapper returns the create status without retrying and removes that container

### Requirement: Read-only engine queries are bounded
Every read-only engine query (`info`, `version`, `ps`, image and container existence and inspection, the session container engine's readiness query) SHALL be bounded by a timeout. A response with a carriage return or extra records SHALL be refused. `create`, `start`, `build` and `pull` SHALL NOT be bounded.

#### Scenario: Stalled engine query
- **WHEN** a read-only engine query does not answer
- **THEN** the wrapper stops after the query timeout with the query's diagnostic and creates no container

### Requirement: First-user setup guidance
The `README.md` Quick Start, wrapper help and setup guidance SHALL name `--hull-setup` (`--hull-install` on Windows) as the first step for new users and show the managed command. `docs/linux.md` SHALL explain the explicit operator alternative. `README.md` SHALL state that provider is the setup default, and its Codex notes SHALL state that offline sessions cannot reach the OpenAI API.

#### Scenario: User follows first-run guidance
- **WHEN** a new user reads the help or `README.md`
- **THEN** they find how to run setup and then use its managed command
- **AND** they learn that offline cannot reach the OpenAI API and that no unrestricted fallback is automatic

#### Scenario: Operator chooses a mode explicitly
- **WHEN** an operator reads the network modes in `README.md` and the direct launches in `docs/linux.md`
- **THEN** they explain that `HULL_JADE_NETWORK` selects offline, mirror, provider or unrestricted, that builds need `HULL_JADE_MAINTENANCE=1`, and that selecting a mode does not prove restricted readiness

### Requirement: Local or explicit same-host Unix execution
The wrapper SHALL support local Podman and explicit absolute Unix `CONTAINER_HOST` on the same Linux host. Before any Podman query, it SHALL reject nonempty `CONTAINER_CONNECTION`, non-Unix or non-absolute `CONTAINER_HOST`, and Unix paths containing only slashes. Service-remote operation without an explicit Unix endpoint and unverifiable service-remote status SHALL fail closed before image operations.

#### Scenario: Unsupported connection
- **WHEN** the caller selects a named connection, TCP/SSH endpoint, or implicit remote engine
- **THEN** startup fails with guidance to use local Podman or an explicit same-host Unix socket

#### Scenario: Wrapper inside a container
- **WHEN** `CONTAINER_HOST` names an absolute Unix socket for a verified same-host Linux rootless engine
- **THEN** the wrapper can use that engine while preserving host absolute paths for workspace and state bind sources

#### Scenario: Slash-only Unix endpoints
- **WHEN** `CONTAINER_HOST` is `unix://`, `unix:///`, `unix:////`, or any endpoint whose path consists only of slashes
- **THEN** startup fails with guidance to supply an absolute socket path beyond the root directory
- **AND** no Podman query, image operation, or session creation occurs

#### Scenario: Valid absolute socket path
- **WHEN** `CONTAINER_HOST` names an absolute path containing a non-slash character and the selected service satisfies the engine checks
- **THEN** the endpoint is accepted without changing its path or requiring a local engine

### Requirement: Preserve Podman verification response boundaries
The wrapper SHALL validate complete successful Podman verification responses, allowing zero or one final LF terminator. After removing at most one terminator, the launch response SHALL have exactly one record. Additional blank or nonblank records and CR characters SHALL be rejected before image operations or startup. Failed queries SHALL remain failures even when their output looks valid.

#### Scenario: Normal response termination
- **WHEN** a successful launch response contains one valid record, with no final LF or exactly one final LF
- **THEN** record-boundary validation accepts the response and the existing field checks still apply

#### Scenario: Extra blank records
- **WHEN** the verification response contains leading, interior, or additional trailing blank records beyond its required format
- **THEN** startup fails before image inspection, building, or session creation
- **AND** trailing newlines are not silently discarded to make the response valid

#### Scenario: Extra nonblank records or CR
- **WHEN** a response includes an additional nonblank record or a CR character
- **THEN** the wrapper rejects it as an invalid verification response

#### Scenario: Failed query with valid-looking output
- **WHEN** a verification query exits nonzero after writing otherwise valid records
- **THEN** startup fails and no image operation or session creation occurs

### Requirement: Document verification input boundaries
Help and `docs/linux.md` (linked from `README.md`) SHALL explain that an explicit same-host Unix `CONTAINER_HOST` needs an absolute socket path beyond the root directory. `docs/linux.md` SHALL state that named connections, TCP/SSH endpoints and rootful engines are refused.

#### Scenario: Diagnose rejected verification
- **WHEN** a user reads the connection guidance in help or `docs/linux.md`
- **THEN** they find the endpoint constraint and the endpoint kinds the wrapper refuses

### Requirement: Codex native sandbox under the outer boundary
Because Codex's own command sandbox cannot run under the guard, the wrapper SHALL add a protected `-c sandbox_mode="danger-full-access"` before the user's arguments in restricted Codex launches, and SHALL NOT add it in `unrestricted`. Because Codex's shared background server needs a Unix listener that the guard denies, those launches SHALL also add a protected `--no-daemon` before the overrides. Codex sandbox settings SHALL NOT broaden the outer boundary or weaken the guard.

#### Scenario: Codex runs a command in a restricted session
- **WHEN** Codex executes a shell command in offline, mirror or provider mode without operator sandbox arguments
- **THEN** the command runs under the guard with Codex's own sandbox disabled by the protected override
- **AND** the command has no network or IPC access beyond the selected mode

#### Scenario: Codex sandbox disabled by the agent
- **WHEN** writable configuration or `--yolo` disables Codex's own sandbox
- **THEN** the outer guard, network and proxy restrictions remain unchanged

#### Scenario: Operator selects a sandbox explicitly
- **WHEN** the operator passes `--sandbox` or `-c sandbox_mode=...` after the protected override in a restricted mode
- **THEN** the operator's value takes effect, and a Codex sandbox that cannot start fails before the command with the guard unchanged

#### Scenario: Unrestricted keeps Codex's sandbox
- **WHEN** an unrestricted Codex launch starts
- **THEN** no sandbox override and no `--no-daemon` are added, and Codex's own sandbox works as before

#### Scenario: Restricted launch without the embedded-mode notice
- **WHEN** Codex starts in offline, mirror or provider mode, interactively or with a subcommand such as `exec`, `login` or `mcp`
- **THEN** it runs embedded without printing `Running without the shared background server`

### Requirement: Separate OpenAI authentication profiles
Provider mode SHALL require a named protected profile. `openai-api` SHALL allow only `api.openai.com:443`. `openai-account` SHALL authorize only the measured hosts for ChatGPT sign-in without a browser callback, token refresh, model use and the OpenAI documentation MCP server. The explicitly selected extension `openai-api-docs` SHALL add only the measured documentation MCP hosts to `openai-api`. Wildcards SHALL NOT be used; other providers SHALL need separately named profiles.

#### Scenario: API profile
- **WHEN** `openai-api` is selected
- **THEN** only `api.openai.com:443` is reachable, and account login and unrelated feature hosts are denied

#### Scenario: Account profile inventory
- **WHEN** `openai-account` is selected
- **THEN** exactly its measured, dated host list (`auth.openai.com`, `chatgpt.com` and `developers.openai.com`, on 443) is reachable
- **AND** the inventory records the Codex version and the source documentation date

#### Scenario: Browser-callback sign-in remains unsupported
- **WHEN** a user starts the ChatGPT browser sign-in that needs a host browser to reach a callback port in the container
- **THEN** no port is published and no host-network exception is added
- **AND** documentation names the supported sign-in methods, such as device-code login or an API key

#### Scenario: API key reaches only the API profile
- **WHEN** a provider session uses `openai-api` or `openai-api-docs` and the host sets `OPENAI_API_KEY`
- **THEN** the key is passed to the container by name
- **AND** `openai-account`, operator-defined profiles, offline and unrestricted sessions receive no API key from the wrapper

#### Scenario: Extra variables cannot carry the key to another method
- **WHEN** `HULL_JADE_ENV_VARS` lists `OPENAI_API_KEY` in a provider session using `openai-account`
- **THEN** the name is skipped with a notice
- **AND** in an unrestricted session the listed key is forwarded by name

#### Scenario: Documentation MCP with an extension profile
- **WHEN** an operator selects `openai-account` or `openai-api-docs` and the shared configuration declares the OpenAI documentation MCP server
- **THEN** the MCP server starts through the relay and reaches only the measured documentation host, in addition to the sign-in or API hosts
- **AND** other remote MCP servers stay denied

#### Scenario: Base profiles stay unchanged and default
- **WHEN** an operator runs setup or uses `openai-api`
- **THEN** setup proposes `openai-account` for the account method and `openai-api` for the API method, `openai-api` denies the documentation host, and `openai-api-docs` requires an explicit `HULL_JADE_NETWORK_PROFILE` and its own qualification

### Requirement: Protected Codex arguments by mode
In offline, mirror and provider Codex sessions, the agent part SHALL place `--no-daemon` and `-c sandbox_mode="danger-full-access"` before the approval bypass and the user's arguments. Provider sessions SHALL also receive the protected `-c` overrides that disable update checks, analytics, feedback, OTEL export, apps and plugins. Unrestricted sessions, shell mode and the qualification probe SHALL receive none of them.

#### Scenario: Provider session arguments
- **WHEN** a provider Codex session starts with `HULL_JADE_YOLO=1` and the user arguments `exec "a b"`
- **THEN** the application runs `/usr/local/bin/codex --no-daemon -c sandbox_mode="danger-full-access"`, then the provider overrides, then `--yolo`, then `exec` and `a b` as two arguments

#### Scenario: Offline session arguments
- **WHEN** an offline Codex session starts
- **THEN** it receives `--no-daemon` and the sandbox override, and none of the provider overrides

#### Scenario: Mirror session arguments
- **WHEN** a mirror Codex session starts with `OPENAI_API_KEY` set on the host
- **THEN** it receives `--no-daemon` and the sandbox override after the relay's `--mirror-only` switch, none of the provider overrides, and no `OPENAI_API_KEY`

#### Scenario: Unrestricted and shell sessions
- **WHEN** an unrestricted Codex session or any shell session starts
- **THEN** neither `--no-daemon` nor any `-c` override is added
