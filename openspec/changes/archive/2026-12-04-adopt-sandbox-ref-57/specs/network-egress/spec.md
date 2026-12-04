# Spec Delta

## MODIFIED Requirements

### Requirement: Credential-free local enforcement qualification
`--container-qualify` and an eligible protected managed restricted launch needing fresh evidence SHALL run a bounded credential-free gate through the production launch and guard path and write a protected report. The qualified code identity SHALL include `launcher/core.sh` and `agent/launcher.sh`. Required denial checks SHALL have positive controls or show enforcing syscall rejection; missing fixtures, skipped checks, unrelated connectivity failure, or unavailable transport evidence SHALL fail qualification.

#### Scenario: Mandatory IP and IPC controls
- **WHEN** offline, mirror or provider mode is qualified
- **THEN** the gate verifies direct IPv4/IPv6 denial, no external DNS/UDP path, denial of existing and late external Unix endpoints, host-bind socket publication, alternate socket families and pair retargeting
- **AND** loopback and connected-pair exchange, descendant enforcement and caller-owned file persistence succeed

#### Scenario: Provider boundary qualification
- **WHEN** provider mode is qualified
- **THEN** controlled TLS endpoints exercise matching CONNECT/SNI with certificate verification, zero-byte rejection of mismatched SNI, denied authority and fail-closed channel or proxy loss
- **AND** fixture policies and certificates never modify production inventories or CA defaults

#### Scenario: Probe or smoke check is insufficient
- **WHEN** only an ABI query, socket creation, version query or a smoke check succeeds
- **THEN** no successful report is issued and restricted startup stays blocked

#### Scenario: Documented requalification triggers
- **WHEN** the host reboots, or the active SELinux/AppArmor policy cannot be identified
- **THEN** a protected managed launch qualifies on the new boot before application execution, and a direct manual launch requires `--container-qualify` for that boot
- **AND** an unidentifiable policy prevents evidence reuse and forces full qualification before restricted application execution
- **AND** the shipped release acceptance inventory is empty and the gate cannot add entries, so no installation reports release-measured

#### Scenario: Host kernel without IPv6
- **WHEN** the engine host has no IPv6 support, observed as a missing `/proc/sys/net/ipv6` and `EAFNOSUPPORT` on `AF_INET6` socket creation
- **THEN** the gate uses an IPv4-only positive-control network and peer
- **AND** the IPv6 denial is evidenced by `EAFNOSUPPORT` on `AF_INET6` socket creation in both the unconfined control and the guarded probe
- **AND** every other required check runs unchanged

#### Scenario: Inconsistent IPv6 evidence
- **WHEN** the detected IPv6 state is neither clearly present nor clearly absent, or the fixture network, peer addresses, control or guarded probe contradict it
- **THEN** qualification fails without a report and without falling back to the other path

#### Scenario: IPv6 state is bound to the report
- **WHEN** a report was issued for one IPv6 state and the host later runs with the other state
- **THEN** the report is stale and restricted startup requires new qualification evidence

#### Scenario: Mirror boundary qualification
- **WHEN** mirror or provider mode is qualified
- **THEN** a protected fixture independently demonstrates an approved read through the production guard, relay and trusted service, and denial of writes, disallowed routes and client credentials at the upstream
- **AND** fixture policy and trust inputs remain isolated from production inputs, mirror and offline modes deny provider CONNECT, and loss of the trusted peer fails closed
- **AND** reports bind the installed mirror implementation, protocol and fixture revisions

### Requirement: Single protected agent profile
All Codex-specific values used by shared network, launcher and setup components SHALL come from one data-only `agent/profile.json` and its provider policy file, mirrored and checked in `agent/launcher.sh`. They cover wrapper, variable, image, label, state, native home/command/exec/config, auth and policy fields without selecting who builds the runtime image. Both files SHALL be schema-validated, trusted-path checked, bound into qualification identity, and outside writable mounts.

#### Scenario: Invalid or unprotected profile
- **WHEN** the profile is missing, malformed, has duplicate or unknown keys, fails validation, or is reachable through a writable mount or escaped symlink
- **THEN** qualification and restricted startup fail before Codex runs, name the profile and use no built-in defaults

#### Scenario: Profile not taken from the workspace
- **WHEN** the workspace contains a file with the profile's name or layout
- **THEN** the wrapper uses only the profile in its protected checkout

#### Scenario: Profile changed after qualification
- **WHEN** the installed profile or provider policy differs from the one recorded in the current qualification report
- **THEN** a protected managed launch must obtain new evidence through the fixed gate for the effective profile and policy before starting Codex
- **AND** a direct launch outside managed bootstrap is refused with setup or requalification guidance until a current report exists

#### Scenario: Writable launcher core
- **WHEN** `launcher/core.sh` or `agent/launcher.sh` in the installation is writable by others or reachable through a writable mount
- **THEN** restricted preflight fails naming the file

#### Scenario: Obsolete or mistyped launcher fields
- **WHEN** the profile declares `install.runtime_build`, a relative `native.exec` or a non-boolean `native.exec_tmp`
- **THEN** profile validation fails naming the field
