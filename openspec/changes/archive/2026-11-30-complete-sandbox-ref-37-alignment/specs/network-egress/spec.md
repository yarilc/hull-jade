# Spec Delta

## MODIFIED Requirements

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
