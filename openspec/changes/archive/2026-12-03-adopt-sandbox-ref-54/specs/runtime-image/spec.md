## MODIFIED Requirements

### Requirement: Document image and build-context policy

`docs/linux.md` (linked from `README.md`) SHALL explain that image builds need the exact `CODEX_CONTAINER_MAINTENANCE=1`, that a build uses only the inputs `.containerignore` admits, that built images record a `build-inputs-hash` label and launches refuse stale images with the rebuild command, and that `--container-build` alone builds and exits without starting a session.

#### Scenario: Maintainer adds a local build input
- **WHEN** a maintainer reads the build guidance in `docs/linux.md` before adding a local COPY or ADD instruction
- **THEN** they learn that the build uses only inputs admitted by `.containerignore`, so a new input must be included there
