## ADDED Requirements

### Requirement: Basic setup questions and defaults
Basic setup SHALL ask for the agent memory, CPU and process limits with respective defaults `4g`, `2` and `512`, then ask whether to trust a host CA bundle with default `no`. When trust is enabled, it SHALL ask for a bundle file with default `/etc/ssl/certs/ca-certificates.crt`. These defaults apply on first setup and reruns.

#### Scenario: Effective default answers
- **WHEN** the user accepts the basic questionnaire defaults
- **THEN** setup records the three specified resource limits and leaves host CA trust disabled
- **AND** it does not ask for a bundle path

#### Scenario: CA opt-in inside a Podman Machine
- **WHEN** the user enables host CA trust on Windows or macOS
- **THEN** the prompt gives the specified default and identifies the path as one readable inside the Linux machine
- **AND** setup requires a readable regular file before preparing images under the selected trust settings

#### Scenario: Basic setup skips advanced questions
- **WHEN** the user runs basic setup with a usable service
- **THEN** the only questions are the basic questionnaire and any outstanding acknowledgement for the selected network mode
- **AND** authentication uses the existing credentials or prints pending instructions without asking to log in

## MODIFIED Requirements

### Requirement: Dedicated interactive setup invocation
`--container-setup` SHALL run basic setup and `--container-advanced-setup` SHALL run advanced setup before ordinary runtime preflight. Each command SHALL require an interactive terminal and SHALL be used alone. Setup SHALL never implicitly start an ordinary Codex session. Help SHALL take precedence, describe both commands and remain side effect free.

#### Scenario: Setup before runtime configuration exists
- **WHEN** a terminal user requests either setup command with no protected installation or prepared image
- **THEN** setup runs its prerequisite checks and questionnaire without requiring either
- **AND** the option is not passed to Codex

#### Scenario: Unattended or ambiguous invocation
- **WHEN** a setup command is combined with another argument or has no interactive terminal
- **THEN** it fails with usage guidance before mutations or image operations

#### Scenario: Help takes precedence
- **WHEN** help is requested together with either setup command and invalid configuration
- **THEN** help succeeds without loading managed preferences, prompting or requiring Podman

### Requirement: Workflow questionnaire with explicit defaults
Basic setup SHALL select Codex's `provider` mode. For choices omitted from the basic questionnaire, it SHALL resolve the defaults the advanced questionnaire would offer, including compatible saved settings, subject to the basic overrides for networking, resources, CA trust and YOLO. Advanced setup SHALL offer the existing conditional choices and saved answers.

#### Scenario: First basic setup
- **WHEN** Codex is installed for the first time through basic setup
- **THEN** setup selects `provider` with account authentication
- **AND** it uses shared state, the current workspace and the default installation, command and runtime paths

#### Scenario: Basic rerun over advanced preferences
- **WHEN** basic setup reruns over an installation with a saved mode different from `provider`
- **THEN** basic setup selects `provider`
- **AND** it retains applicable defaults for the other omitted settings, including a supported saved provider authentication method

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

### Requirement: Optional authority requires deliberate selection
Advanced setup SHALL explain and require deliberate choices for unrestricted networking, permission bypass, worktree-parent exposure and host CA trust. Basic setup SHALL enable Codex permission bypass (`CODEX_YOLO`) and SHALL require opt-in for CA trust. Neither workflow SHALL offer host Podman delegation.

#### Scenario: Restricted networking and delegation conflict
- **WHEN** a rerun finds saved preferences with host delegation
- **THEN** setup explains that image toolchains replaced delegation and saves preferences without it
- **AND** it never silently broadens networking

#### Scenario: Launch service without delegation
- **WHEN** setup uses a launch service
- **THEN** no saved setting grants a host Podman socket to Codex

#### Scenario: Supported permission bypass
- **WHEN** basic setup runs for Codex
- **THEN** its plan and saved preferences enable `CODEX_YOLO`

### Requirement: User-scoped Podman service preparation
Basic setup SHALL use a verified same-host Unix endpoint and SHALL stop with guidance when it cannot resolve one. Advanced setup SHALL retain the option to enable and start `podman.socket` through a working systemd user session with explicit confirmation. Both workflows SHALL verify the selected rootless endpoint before image operations.

#### Scenario: User socket activation accepted
- **WHEN** advanced setup requires the default service, the user manager is usable and the user confirms
- **THEN** it enables and starts the user socket, verifies the exact endpoint and reports the persistent effect

#### Scenario: Existing explicit service
- **WHEN** setup selects a verified same-host Unix endpoint
- **THEN** it uses that endpoint without replacing it or starting an unrelated service
- **AND** unsupported remote and named contexts stay rejected

#### Scenario: No working systemd user session
- **WHEN** advanced setup needs a service and activation is unavailable or declined
- **THEN** it gives the applicable foreground-service instructions and stops until it can verify an endpoint
- **AND** it does not start an unmanaged background daemon or change the init system

### Requirement: Reviewed setup mutations and maintenance
Both workflows SHALL display the effective configuration and planned effects, including that host pulls and builds take place outside runtime filtering. Basic setup SHALL apply its displayed plan and refresh prepared images and the guard where applicable. Advanced setup SHALL retain separate refresh and explicit apply questions. Maintenance authorization SHALL be scoped to setup.

#### Scenario: Basic refresh with valid artifacts
- **WHEN** basic setup finds valid artifacts from an earlier release
- **THEN** its plan announces refresh and it follows the existing refresh path for prepared images and guard compilation where applicable
- **AND** it proceeds without refresh or apply questions

#### Scenario: Review declined
- **WHEN** the user declines advanced apply before preparation
- **THEN** no release is activated and no image pull or build occurs
- **AND** any previously approved service change is reported separately

#### Scenario: Approved build
- **WHEN** either workflow applies preparation requiring image builds
- **THEN** only the setup maintenance operations receive exact authorization
- **AND** ordinary launches still require separate authorization for missing-image builds or refreshes

### Requirement: Provider residual exfiltration acknowledgement
Setup SHALL require explicit acknowledgement on first use of each of `provider` and `mirror` in a protected installation and SHALL reuse that acknowledgement across both commands. The provider notice SHALL describe data sent to its allowed hosts with foreign credentials. The mirror notice SHALL explain visibility of permitted request paths and timing to upstreams.

#### Scenario: Operator acknowledges the notice
- **WHEN** either workflow selects provider without a valid acknowledgement
- **THEN** it shows the provider notice before any authentication question and requires an explicit yes to continue
- **AND** acceptance is recorded as protected setup state distinct from launch authority

#### Scenario: Repeat use or switch
- **WHEN** setup selects a mode with a valid acknowledgement recorded by either workflow
- **THEN** it skips the notice and question for that mode
- **AND** acceptance of one mode does not cover the other

#### Scenario: Operator declines the notice
- **WHEN** the user declines the provider notice
- **THEN** basic setup stops before installation preparation, and advanced setup returns to network selection
- **AND** setup records no acceptance and chooses no substitute mode automatically

#### Scenario: Rerun or non-provider mode
- **WHEN** setup reruns with an earlier saved provider or mirror selection and no acknowledgement
- **THEN** the saved preference does not imply acceptance
- **AND** setup shows neither notice for an offline or unrestricted selection

#### Scenario: Operator declines the mirror notice
- **WHEN** the user declines the mirror notice
- **THEN** basic setup stops before installation preparation, and advanced setup returns to network selection
- **AND** neither workflow records mirror acceptance or selects another mode automatically

#### Scenario: Operator acknowledges the mirror notice
- **WHEN** either workflow selects mirror without a valid acknowledgement
- **THEN** it explains what upstreams can observe and requires an explicit yes before proceeding
- **AND** it records the acceptance for mirror independently of provider

### Requirement: Setup collects agent resource budgets and session lifetime
Both workflows SHALL validate the budget answers using the launcher's rules and reprompt after an invalid answer. Advanced setup SHALL also ask for session lifetime and offer any saved budget and lifetime values. Basic setup SHALL use the normal lifetime default for the installation without asking. The plan SHALL show all four effective settings.

#### Scenario: First setup accepts defaults
- **WHEN** a fresh installation uses the defaults in either workflow
- **THEN** it records memory `4g`, CPU `2`, processes `512` and lifetime `0`
- **AND** it lists them in the plan

#### Scenario: Invalid answer is asked again
- **WHEN** a budget answer is invalid, such as a unitless memory value
- **THEN** setup explains the accepted format and repeats that question without saving the invalid value

#### Scenario: Rerun proposes saved values
- **WHEN** an installation has saved memory `8g` and lifetime `3600`
- **THEN** advanced setup offers both saved values
- **AND** basic setup offers memory `4g` and carries forward lifetime `3600` without a question

### Requirement: Setup without a launch service offers only unrestricted networking
Setup SHALL check same-host service availability. When no verified endpoint resolves, basic setup SHALL stop with guidance to make one available. When no service is reachable or startable, advanced setup SHALL offer only unrestricted mode, explain why and require explicit confirmation.

#### Scenario: Host without systemd user manager or service
- **WHEN** no same-host service answers and no usable systemd user manager is available
- **THEN** basic setup stops without enabling a service, applying an installation or falling back to unrestricted
- **AND** advanced setup can proceed with the local engine only after explicit unrestricted confirmation

#### Scenario: Local endpoint leaves CONTAINER_HOST unset
- **WHEN** advanced setup saves the local engine endpoint
- **THEN** smoke and managed launch use Podman without `CONTAINER_HOST`, and empty `CONTAINER_HOST` or `CONTAINER_CONNECTION` counts as unset

#### Scenario: Confirmation declined
- **WHEN** the user declines the only available unrestricted choice in advanced setup
- **THEN** setup ends with status 1 before changes and explains how to make a same-host service available, including `CONTAINER_HOST` for a Unix endpoint

#### Scenario: Saved restricted mode without a service
- **WHEN** setup reruns over a restricted configuration and the service is no longer available or startable
- **THEN** basic setup refuses to replace it with unrestricted
- **AND** advanced setup requires explicit confirmation before selecting unrestricted

#### Scenario: Service reachable or startable
- **WHEN** a service is reachable or startable
- **THEN** advanced setup offers every mode the profile allows
- **AND** basic setup proceeds only with a verified endpoint for its selected restricted mode

#### Scenario: Explanation names no runtime directory
- **WHEN** setup explains how to make a service available after detecting no reachable or startable service
- **THEN** it refers to the setup guide and does not invent a socket path from `XDG_RUNTIME_DIR`

### Requirement: Setup labels wrapper-owned directories on SELinux hosts
When the verified engine reports SELinux enabled, guided setup SHALL list in its plan the wrapper's state directories and toolchain library that lack a container-accessible label. When applying the basic plan or after explicit advanced apply consent, it SHALL give them the shared container label and report each change as a persistent preparation effect. Setup SHALL also label its own disposable smoke workspace, and SHALL never label operator workspaces.

#### Scenario: Fresh setup on an SELinux host
- **WHEN** the engine reports SELinux enabled and the state directories and toolchain library are in a home where confined containers cannot write or map files
- **THEN** the setup plan lists those directories for container labeling
- **AND** during apply setup labels them before the smoke check, the smoke session can write its configuration directory, and the preparation effects list each labeled directory

#### Scenario: Directories already usable by containers
- **WHEN** a state directory or the toolchain library already has the shared container label or lies on a filesystem mounted with a fixed context
- **THEN** setup neither lists nor relabels it

#### Scenario: Engine without SELinux
- **WHEN** the engine reports SELinux disabled
- **THEN** the plan lists no labeling and setup changes no label

#### Scenario: Operator workspaces
- **WHEN** setup prepares an installation
- **THEN** no operator workspace or project directory is listed or labeled
