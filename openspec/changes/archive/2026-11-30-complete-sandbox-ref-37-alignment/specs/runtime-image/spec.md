# Spec Delta

## MODIFIED Requirements

### Requirement: Build automatically only for a missing image
Without an explicit build request, the wrapper SHALL use an existing selected image on image-existence status 0 and, only with exact `CODEX_CONTAINER_MAINTENANCE=1`, build it on status 1. Without it a missing image SHALL stop startup with maintenance guidance before any pull or build. Any other inspection status SHALL stop startup with no build, creation or application start. An existing image whose `build-inputs-hash` label does not match the current build inputs SHALL be refused with rebuild guidance. Engine, leftover delegation opt-in, network-mode, policy and state preconditions SHALL run before image operations.

#### Scenario: Image exists
- **WHEN** inspection of the selected image returns 0 and its `build-inputs-hash` label matches
- **THEN** the wrapper uses that image without building it

#### Scenario: Stale image
- **WHEN** the Containerfile or another build input changed after the image was built, or the image has no `build-inputs-hash` label
- **THEN** a launch without `--container-build` stops before creation and names the rebuild command

#### Scenario: Relay revision module changed
- **WHEN** only `network/revisions.py` changed after the image was built
- **THEN** the image's `build-inputs-hash` label no longer matches, and a launch without `--container-build` stops before creation and names the rebuild command

#### Scenario: Image is missing
- **WHEN** inspection returns 1 and `CODEX_CONTAINER_MAINTENANCE=1` is set
- **THEN** the wrapper builds the selected image and proceeds only if the build succeeds

#### Scenario: Image is missing without maintenance authorization
- **WHEN** inspection returns 1 and maintenance is not exactly authorized
- **THEN** the wrapper exits before any pull or build with guidance for an operator maintenance invocation
- **AND** neither provider nor unrestricted mode implicitly authorizes the build

#### Scenario: Inspection fails
- **WHEN** inspection returns 125 or another status other than 0 or 1
- **THEN** the wrapper reports an inspection failure and does not build or start a session

#### Scenario: Restricted preconditions gate the build
- **WHEN** a restricted session, including the default provider mode, lacks a protected installation or its provider settings, selects an invalid policy or an unsupported backend, or carries a leftover exact `CODEX_CONTAINER_PODMAN=1`
- **THEN** startup fails before any build, even with maintenance authorization

### Requirement: Exclude repository content from build inputs by default

The project SHALL provide a `.containerignore` that excludes all application build inputs except the current `Containerfile` and the agent-side relay inputs `network/relay.py`, `network/mux.py` and `network/revisions.py`. Repository metadata, local configuration and state, credentials, caches, documentation, tests, other network files, and newly added unrelated files SHALL be excluded at every depth. Build tooling metadata required to apply the ignore policy SHALL remain usable.

#### Scenario: Repository includes sensitive and unrelated files
- **WHEN** a build context contains `.git`, `.codex`, `.env`, nested credentials or caches, test state, documentation, tests, and an otherwise unknown file
- **THEN** these files are unavailable as application build inputs and the Containerfile remains available

#### Scenario: Build needs no local source files
- **WHEN** the current Containerfile is built with the exclusion policy
- **THEN** its package installation and image construction can complete with only the admitted relay inputs from the repository

#### Scenario: Relay inputs are the only network files
- **WHEN** the build context is evaluated
- **THEN** only `network/relay.py`, `network/mux.py` and `network/revisions.py` are available from `network/`, and they are installed at `/opt/sandbox-egress/`

### Requirement: Restricted sessions use an immutable runtime image identity
Offline, mirror and provider launches SHALL resolve the selected runtime image to its immutable image ID before preparation and SHALL create the agent container from that ID. An unresolvable or malformed identity SHALL stop startup. Unrestricted launches MAY keep using the image name.

#### Scenario: Image tag moves during a launch
- **WHEN** the selected tag is rebuilt after a restricted launch has resolved its identity
- **THEN** the session and its qualification check use the resolved ID, not the moved tag

#### Scenario: Identity cannot be resolved
- **WHEN** image inspection fails or returns a malformed ID in a restricted mode
- **THEN** startup fails before agent execution

### Requirement: Proxy image acquisition requires maintenance and a digest
Mirror and provider modes SHALL use the immutable egress proxy image named by `CODEX_CONTAINER_EGRESS_IMAGE`. An absent proxy image SHALL be pulled only with exact `CODEX_CONTAINER_MAINTENANCE=1` and only when the reference is pinned by digest. Otherwise startup SHALL fail with maintenance guidance before agent execution.

#### Scenario: Proxy image absent without authorization
- **WHEN** the proxy image is absent and maintenance is not authorized or the reference has no digest
- **THEN** startup fails without pulling and names the required operator action
