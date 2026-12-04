# Spec Delta

## ADDED Requirements

### Requirement: Shared Windows machine start and stop across sessions
The Windows entry SHALL coordinate dedicated Podman Machine startup and shutdown across all sandbox wrappers using kernel-released exclusive per-session file locks under `%LOCALAPPDATA%\sandboxes`. The first active wrapper SHALL start the dedicated machine via `podman.exe`, concurrent sessions across any wrapper SHALL share it, and the last active wrapper to exit SHALL stop it via `podman.exe`. Host-side Podman Machine commands SHALL run without reading launcher stdin.

#### Scenario: Terminal launch with a different default Podman connection
- **WHEN** an operator invokes `--container-setup`, `--container-advanced-setup`, `--container-install` or an ordinary launch from a terminal with `sandboxes` stopped, no conflicting machine running and another Podman connection set as the default
- **THEN** the entry starts `sandboxes` without waiting for a Podman connection-selection response
- **AND** the existing default Podman connection stays selected and caller input is available to the setup questionnaire or WSL session

#### Scenario: Concurrent sessions across wrappers share one running machine
- **WHEN** two sandbox wrapper sessions run concurrently on Windows and the first session exits
- **THEN** the second session shares the running dedicated machine without restarting it
- **AND** the first exit releases its lock and leaves the machine running until the second session exits

#### Scenario: Last exiting wrapper stops the dedicated machine
- **WHEN** the last running sandbox wrapper session on Windows exits
- **THEN** it releases its session lock, observes no remaining active locks, and stops the dedicated Podman Machine via `podman.exe`

#### Scenario: Terminated console window releases its session lock
- **WHEN** a wrapper's PowerShell process is terminated abruptly while another wrapper session is active
- **THEN** Windows closes and releases the terminated process's exclusive lock handle automatically
- **AND** when the remaining wrapper exits, it detects no active locks and stops the dedicated machine

### Requirement: Host-verified Windows NTFS sandbox data directory
Before setup or launch enters WSL, the Windows entry SHALL ensure `%USERPROFILE%\.config\sandboxes` has no reparse-point ancestors, is not a reparse point, is owned by the current user or `Administrators`, and uses an NTFS DACL with inheritance disabled granting access only to the current user SID, `SYSTEM`, and `Administrators`. Only after passing this check SHALL it forward the trusted host sandbox root into WSL for `drvfs` admission.

#### Scenario: New Windows sandbox root created with user-only NTFS ACL
- **WHEN** `%USERPROFILE%\.config\sandboxes` does not yet exist and the operator runs `--container-setup` or `--container-install` on Windows
- **THEN** the Windows entry creates the directory with inheritance disabled and an explicit NTFS DACL permitting only the current user SID, `SYSTEM`, and `Administrators`
- **AND** it forwards the trusted host sandbox root into WSL so Codex config, state, mirror profiles, preferences, and toolchain recipes persist on the Windows host

#### Scenario: Existing Windows sandbox root with foreign principal or inherited ACL refused
- **WHEN** `%USERPROFILE%\.config\sandboxes` already exists on Windows with inherited permissions or an access rule granting access to a principal outside the current user SID, `SYSTEM`, and `Administrators`
- **THEN** the Windows entry exits with status 1 naming the directory and an explicit repair command before running WSL
- **AND** it does not silently alter existing ACLs on an unsafe directory

#### Scenario: Reparse point in Windows sandbox root path refused
- **WHEN** `%USERPROFILE%\.config\sandboxes` or one of its existing ancestors is an NTFS junction or symbolic link (reparse point)
- **THEN** the Windows entry exits with status 1 naming the link before running WSL

#### Scenario: Trusted host sandbox root forwarded into WSL for setup and ordinary launches
- **WHEN** the Windows sandbox root passes host NTFS ACL and reparse-point checks during setup, install, or ordinary launch
- **THEN** the Windows entry forwards the reserved host-verified sandbox markers into WSL (stripping any caller-supplied `WRAPPER_WINDOWS_*` or `WRAPPER_HOST_*` variables)
- **AND** the WSL side translates the path via `wslpath` and admits `drvfs` privacy only for paths strictly inside that root on a confirmed `drvfs`/`9p` mount

## MODIFIED Requirements

### Requirement: Machine distribution and user selection
The entry SHALL target the dedicated `sandboxes` Podman Machine by default (overrideable via `CODEX_CONTAINER_WINDOWS_MACHINE`), require `podman.exe` and `wsl.exe`, and resolve its WSL distribution and non-root user via `podman machine inspect`, with `CODEX_CONTAINER_WSL_DISTRO` and `CODEX_CONTAINER_WSL_USER` overrides. Names outside `[A-Za-z0-9._-]` SHALL be refused. On ordinary launches, a missing machine, distribution, or user SHALL stop with status 1 and setup guidance.

#### Scenario: Default machine
- **WHEN** neither `CODEX_CONTAINER_WINDOWS_MACHINE` nor `CODEX_CONTAINER_WSL_DISTRO` nor `CODEX_CONTAINER_WSL_USER` is set
- **THEN** the entry targets the dedicated `sandboxes` Podman Machine and resolves its WSL distribution and non-root user from `podman.exe` metadata

#### Scenario: Missing distribution
- **WHEN** the selected dedicated machine is not initialized or its WSL distribution is not registered during an ordinary launch
- **THEN** the entry exits with status 1 naming the machine and `--container-setup` before running anything in WSL, without initializing a machine

#### Scenario: Missing user
- **WHEN** the selected user does not exist in the distribution
- **THEN** the entry exits with status 1 naming the user and the distribution

#### Scenario: Invalid name
- **WHEN** `CODEX_CONTAINER_WINDOWS_MACHINE`, `CODEX_CONTAINER_WSL_DISTRO`, or `CODEX_CONTAINER_WSL_USER` contains a space or a quote
- **THEN** the entry exits with status 1 before running `podman.exe` or `wsl.exe`

#### Scenario: Missing podman executable
- **WHEN** `podman.exe` is not available on `PATH`
- **THEN** setup, install, and ordinary launches exit with status 1 naming `podman.exe` before running WSL

### Requirement: Machine started by Podman
Setup, install, and ordinary launches SHALL run only in a WSL distribution started by Podman and SHALL refuse to proceed when another Podman Machine (such as `podman-machine-default`) is already running. When the dedicated machine exists and is stopped, the entry SHALL acquire a session lock, start it with `podman.exe`, and stop it when the last active wrapper exits. When `/run/user/<uid>` is missing or unwritable, setup and bootstrap SHALL exit with status 1 before any Podman command inside WSL.

#### Scenario: Stopped machine
- **WHEN** the dedicated machine exists and is stopped during an ordinary launch
- **THEN** the entry acquires a session lock, starts the machine with `podman.exe`, runs the session, and stops the machine when no other wrapper session holds a lock

#### Scenario: Another Podman Machine is running
- **WHEN** another Podman Machine such as `podman-machine-default` is already running during setup, install, or an ordinary launch
- **THEN** the entry exits with status 1 naming the running machine and asking the operator to stop it
- **AND** it leaves the conflicting machine running and unchanged

#### Scenario: Distribution started by WSL alone
- **WHEN** the distribution was started by `wsl.exe` and `/run/user/<uid>` is missing or not writable
- **THEN** setup and the launch exit with status 1 before any Podman command inside WSL, asking to run `wsl --terminate <distro>` and retry

#### Scenario: Help with a stopped machine
- **WHEN** `--container-help` runs while the machine is absent or stopped
- **THEN** the entry prints the Windows part and the machine guidance, exits with status 0, and neither initializes nor starts the machine

### Requirement: Setup from the Windows checkout
The Windows entry SHALL run basic or advanced setup interactively and alone inside the dedicated machine's WSL distribution from the invoked checkout or install. Before starting it SHALL verify `%USERPROFILE%\.config\sandboxes` NTFS ACLs, initialize the machine if absent, capture host CA trust for `--import-native-ca`, persist `machine.json`, forward the host sandbox root, and leave `.wslconfig` and WSL resources untouched. On exit it SHALL print session guidance and stop the machine when idle.

#### Scenario: First setup on Windows
- **WHEN** the dedicated `sandboxes` machine does not exist and the user runs `codex-container.ps1 --container-setup` in an interactive terminal
- **THEN** the entry prepares `%USERPROFILE%\.config\sandboxes` with user-only NTFS ACLs, collects the host CA trust choice, initializes the rootless `sandboxes` machine (with `--import-native-ca` when opted in), saves `%USERPROFILE%\.config\sandboxes\machine.json`, starts the machine, forwards basic setup and the verified sandbox root into its WSL distribution, and stops the machine on exit if no other wrapper session is active

#### Scenario: Advanced setup on Windows
- **WHEN** the user runs `codex-container.ps1 --container-advanced-setup` in an interactive terminal
- **THEN** the entry verifies `%USERPROFILE%\.config\sandboxes`, applies any host CA import choice to the dedicated machine (refusing mutation while another wrapper session is active), leaves WSL VM CPU, memory, and volume mounts untouched, forwards advanced setup and the verified sandbox root, and identifies configurable machine paths as paths inside the distribution

#### Scenario: Setup with other arguments
- **WHEN** either setup option is combined with the other setup option or a session argument without a help request
- **THEN** the entry exits with status 1 and usage guidance without running `podman.exe` or WSL

#### Scenario: Setup from the installed copy
- **WHEN** the user runs either setup option through the installed command
- **THEN** setup copies its inputs from `%LOCALAPPDATA%\Programs\codex-container`

### Requirement: Windows entry help
`--container-help` SHALL take precedence over every other argument and print `CODEX_CONTAINER_WINDOWS_MACHINE`, `CODEX_CONTAINER_WSL_DISTRO`, `CODEX_CONTAINER_WSL_USER`, `CODEX_CONTAINER_WSL_INSTALLATION`, supported modes, both setup options, and install/uninstall options, plus wrapper help when the distribution is already running. Help SHALL create no state, query no engine, and never initialize or start a machine, exiting with status 0 even when the machine is unavailable.

#### Scenario: Help with a machine
- **WHEN** the user runs `codex-container.ps1 --container-help` while the machine is already running
- **THEN** the output contains the Windows variables (including `CODEX_CONTAINER_WINDOWS_MACHINE`), `--container-install` and `--container-uninstall`, followed by the wrapper help, and the status is 0

#### Scenario: Help without a machine
- **WHEN** the dedicated machine is not initialized or `podman.exe` or `wsl.exe` is unavailable
- **THEN** the Windows part, both setup options and the machine guidance are printed, no machine is initialized or started, and the status is 0

### Requirement: Environment forwarded by name to the distribution
The entry SHALL forward to the launcher with unchanged values: valid `CODEX_CONTAINER_*` variables except `CODEX_CONTAINER_WSL_*` and `CODEX_CONTAINER_WINDOWS_*`, `CODEX_HOME` when holding a distribution path, `CODEX_YOLO`, `OPENAI_API_KEY`, and names in `CODEX_CONTAINER_ENV_VARS`. It SHALL ignore user `WSLENV`, forward no other Windows or distribution-reserved variables, and restore the PowerShell session's environment on exit.

#### Scenario: Launch settings from PowerShell
- **WHEN** `$env:CODEX_CONTAINER_MEMORY_LIMIT='2g'` is set in PowerShell
- **THEN** the launcher in the distribution receives `CODEX_CONTAINER_MEMORY_LIMIT=2g`

#### Scenario: Listed variable
- **WHEN** `CODEX_CONTAINER_ENV_VARS` is `GH_TOKEN` and `GH_TOKEN` is set in PowerShell
- **THEN** the session receives `GH_TOKEN` by name under the launcher's forwarding rules

#### Scenario: Name reserved by the distribution
- **WHEN** `CODEX_CONTAINER_ENV_VARS` lists `PATH`
- **THEN** the entry does not forward it and prints one notice naming it

#### Scenario: Credential variable of an authentication method
- **WHEN** `OPENAI_API_KEY` is set in PowerShell and the user launches a provider session that uses `openai-api` or `openai-api-docs`
- **THEN** the launcher in the distribution receives `OPENAI_API_KEY` with its value, and the session receives it as on Linux

#### Scenario: Credential variable not set
- **WHEN** `OPENAI_API_KEY` is unset or empty in PowerShell
- **THEN** the entry does not forward it

#### Scenario: Unrelated Windows variable
- **WHEN** `USERPROFILE` is set and not listed
- **THEN** the distribution does not receive it

#### Scenario: Session environment restored
- **WHEN** the launch ends, successfully or not
- **THEN** `WSLENV` and every variable the entry set have their previous values in the PowerShell session

#### Scenario: Name that would split WSLENV
- **WHEN** a Windows variable named `CODEX_CONTAINER_X:BASH_ENV/u` is set
- **THEN** the entry does not forward it, prints a notice naming it, and `BASH_ENV` does not reach the distribution

#### Scenario: Windows path in the configuration-directory variable
- **WHEN** `CODEX_HOME` holds a Windows path, such as one set for native Codex on Windows
- **THEN** the entry does not forward it and prints a notice, so the configuration directory saved by setup applies

### Requirement: Entry directory stays outside writable mounts
A launch through the entry SHALL be refused with status 1 before any engine query when the effective workspace or worktree mount overlaps the entry's directory, `%USERPROFILE%\.config\sandboxes`, or `%LOCALAPPDATA%\sandboxes`, or when any writable state mount overlaps the entry's directory, `%LOCALAPPDATA%\sandboxes`, `machine.json`, `preferences.json`, `shared/mirrors/`, `shared/toolchains/`, or another wrapper's subtree under `%USERPROFILE%\.config\sandboxes`. Drive paths SHALL be compared case-insensitively.

#### Scenario: Launch from the checkout
- **WHEN** the user launches the entry from its own checkout directory or a subdirectory
- **THEN** the launch is refused naming the entry's directory

#### Scenario: Saved worktree scope
- **WHEN** setup saved the worktree scope and the checkout is a sibling of the current project
- **THEN** the launch is refused, because the mounted parent contains the checkout

#### Scenario: Sibling without worktree scope
- **WHEN** the checkout is a sibling of the current project and worktree scope is off
- **THEN** the launch proceeds

#### Scenario: Different letter case
- **WHEN** the location is `c:\WORK\Codex-Container` and the checkout is `C:\Work\codex-container`
- **THEN** the launch is refused

#### Scenario: Writable mount reaches shared machine configuration
- **WHEN** the workspace or its worktree parent overlaps `%USERPROFILE%\.config\sandboxes` or `%LOCALAPPDATA%\sandboxes`
- **THEN** the launch is refused before any engine query

#### Scenario: Wrapper state mount reaches control or sibling paths under %USERPROFILE%\.config\sandboxes
- **WHEN** a state mount targets `%USERPROFILE%\.config\sandboxes`, `machine.json`, `preferences.json`, `shared/mirrors/`, `shared/toolchains/`, or another wrapper's directory (in any letter case)
- **THEN** the launch is refused before any engine query

### Requirement: Network modes from setup, without delegation
On Windows the entry SHALL pass `CODEX_CONTAINER_NETWORK` unset, `unrestricted`, `offline`, `mirror` or `provider` to the launcher, and SHALL accept `--container-qualify`. It SHALL exit with status 1 before running WSL when `CODEX_CONTAINER_PODMAN` is `1`, stating that host Podman delegation was removed and image toolchains replace it. Restricted launches SHALL run the managed bootstrap and per-launch checks.

#### Scenario: Offline session
- **WHEN** setup prepared offline networking in the machine and the user launches the entry from a project directory
- **THEN** the session starts with `network mode=offline` through the machine's launch service and has no network access

#### Scenario: Provider session
- **WHEN** Codex setup prepared provider networking in the machine
- **THEN** the session starts with `network mode=provider` and reaches approved OpenAI hosts through CONNECT and active dependency repositories through the read-only mirror

#### Scenario: Restricted mode without a prepared installation
- **WHEN** `$env:CODEX_CONTAINER_NETWORK='offline'` is set but setup prepared only unrestricted networking
- **THEN** the launch exits with status 1 and the launcher's setup guidance, before any engine query
- **AND** the guidance names `codex-container.ps1 --container-setup` from Windows, not the wrapper path in the distribution

#### Scenario: Qualification
- **WHEN** the user runs `codex-container.ps1 --container-qualify` after an offline setup
- **THEN** the fixed qualification runs in the machine and reports its status

#### Scenario: Delegation requested
- **WHEN** `$env:CODEX_CONTAINER_PODMAN='1'` is set
- **THEN** the entry exits with status 1 stating that delegation was removed and pointing to image toolchains, and WSL runs nothing

#### Scenario: Session with library images
- **WHEN** the library in the machine holds an image toolchain and the user launches an offline session from Windows
- **THEN** the session has its container engine in the machine and runs the image offline

#### Scenario: Mirror session and qualification
- **WHEN** setup in the machine prepares mirror networking and the operator invokes the entry to qualify or launch it
- **THEN** qualification runs through the machine's normal restricted path and the launched session reports `network mode=mirror`
- **AND** `--container-mirror` arguments reach the host management command in the same machine

#### Scenario: Mirror mode requested before preparation
- **WHEN** a Windows invocation explicitly selects mirror mode without a compatible protected installation
- **THEN** it returns setup guidance for the Windows entry before application execution

#### Scenario: Managed launch on a new WSL kernel boot
- **WHEN** a managed Windows invocation starts a prepared machine whose current Linux boot has no matching evidence for the selected restricted mode
- **THEN** the guest bootstrap runs the fixed qualification before launching Codex, under the same machine session lease
- **AND** if the WSL kernel and all other identity fields still match a reusable report, the bootstrap reuses it
