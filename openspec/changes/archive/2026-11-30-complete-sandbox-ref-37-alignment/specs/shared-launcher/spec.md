# Spec Delta

## MODIFIED Requirements

### Requirement: Protected Codex arguments by mode
In offline, mirror and provider Codex sessions, the agent part SHALL place `--no-daemon` and `-c sandbox_mode="danger-full-access"` before the approval bypass and the user's arguments. Provider sessions SHALL also receive the protected `-c` overrides that disable update checks, analytics, feedback, OTEL export, apps and plugins. Unrestricted sessions, shell mode and the qualification probe SHALL receive none of them.

#### Scenario: Provider session arguments
- **WHEN** a provider Codex session starts with `CODEX_YOLO=1` and the user arguments `exec "a b"`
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
