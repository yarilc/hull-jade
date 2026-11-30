# Spec Delta

## MODIFIED Requirements

### Requirement: First-user setup guidance
README, wrapper help and setup guidance SHALL name `--container-setup` as the first step for new users. They SHALL explain the managed launcher and the explicit operator alternative. They SHALL state that provider is the default mode, and that offline sessions cannot reach the OpenAI API.

#### Scenario: User follows first-run guidance
- **WHEN** a new user reads the help or the README
- **THEN** they find how to run setup and then use its managed launcher
- **AND** they learn that offline cannot reach the OpenAI API and that no unrestricted fallback is automatic

#### Scenario: Operator chooses a mode explicitly
- **WHEN** an operator reads the guidance
- **THEN** it explains that `CODEX_CONTAINER_NETWORK` selects offline, mirror, provider or unrestricted, that builds need `CODEX_CONTAINER_MAINTENANCE=1`, and that selecting a mode does not prove restricted readiness
