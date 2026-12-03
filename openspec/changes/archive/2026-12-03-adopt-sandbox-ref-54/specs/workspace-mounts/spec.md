## MODIFIED Requirements

### Requirement: Document mount scope and limitations

Wrapper help SHALL explain the flag's parent mount and preserved working directory. `README.md` SHALL show concise worktree invocation, and the linked `docs/security.md` guide SHALL include Codex and shell examples from a worktree root, describe direct-parent selection without Git root discovery, and explain that the parent and all its contents become writable while Git metadata outside that parent is not exposed by the flag.

#### Scenario: Review help and worktree guidance
- **WHEN** a user reads `--container-help`, `README.md` and `docs/security.md`
- **THEN** the flag and its mount behavior are documented
- **AND** `docs/security.md` explains nested-directory behavior and that sensitive parents such as the home directory are refused
