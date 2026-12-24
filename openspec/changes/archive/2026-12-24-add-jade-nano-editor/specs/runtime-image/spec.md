# Spec Delta

## ADDED Requirements

### Requirement: A terminal editor is available in the runtime image

The runtime image SHALL provide the `nano` terminal editor through the `nano` command.

#### Scenario: Invoke nano

- **WHEN** a user runs `nano --version` in a container started from the runtime image
- **THEN** nano reports its version and exits successfully
