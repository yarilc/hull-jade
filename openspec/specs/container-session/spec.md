# container-session Specification

## Purpose

Provide reliable container sessions under concurrent starts, redirected input, application failures, and caller interruptions while restricting cleanup to the invocation's own container.

## Requirements

### Requirement: Case-insensitive YOLO environment values
`HULL_JADE_YOLO` SHALL add `--yolo` before a Codex session's unchanged user arguments when enabled.

#### Scenario: Enabled YOLO
- **WHEN** `HULL_JADE_YOLO` is enabled for a Codex invocation with user arguments
- **THEN** the wrapper adds `--yolo` before the unchanged user arguments, retaining their order and boundaries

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
Provider mode SHALL require a named protected profile. `openai-api` SHALL allow only `api.openai.com:443`. `openai-account` SHALL authorize only the measured hosts for ChatGPT sign-in without a browser callback, token refresh, model use and the OpenAI documentation MCP server. The explicitly selected extension `openai-api-docs` SHALL add only the measured documentation MCP hosts to `openai-api`.

#### Scenario: API profile
- **WHEN** `openai-api` is selected
- **THEN** only `api.openai.com:443` is reachable, and account login and unrelated feature hosts are denied

#### Scenario: Account profile inventory
- **WHEN** `openai-account` is selected
- **THEN** exactly its measured, dated host list (`auth.openai.com`, `chatgpt.com` and `developers.openai.com`, on 443) is reachable
- **AND** the inventory records the Codex version and the source documentation date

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

### Requirement: Runtime image entrypoint and home
The runtime image SHALL use `codex` as its entrypoint with `HOME=/hull-home` and `CODEX_HOME=/hull-home/.codex`, and `/workspace` as the working directory. Its home SHALL be created in a layer and contain no baked-in credentials.

#### Scenario: Image entrypoint and home
- **WHEN** a container starts from the runtime image
- **THEN** its entrypoint is `codex`, `HOME` is `/hull-home`, and `CODEX_HOME` is `/hull-home/.codex`
