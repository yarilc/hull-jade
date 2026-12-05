# Spec Delta

## MODIFIED Requirements

### Requirement: Operator-selected runtime modes
The wrapper SHALL accept `HULL_JADE_NETWORK=offline|mirror|provider|unrestricted` from explicit operator configuration or the validated managed launcher. `mirror` SHALL require explicit selection or a validated saved operator choice. An ordinary launch with an unset or empty mode SHALL select `provider`, and SHALL stop with setup guidance before engine calls, state creation or image operations when the provider settings are missing. Other values SHALL fail before image operations. Only explicit `unrestricted` SHALL remove the runtime destination boundary. Agent-writable configuration SHALL NOT select or broaden the outer policy.

#### Scenario: Missing and invalid selection
- **WHEN** an ordinary invocation leaves the mode unset or empty without provider settings
- **THEN** it exits nonzero with setup-required guidance naming `--hull-setup` and `HULL_JADE_NETWORK`, before any engine call or state creation
- **AND** an unknown nonempty mode fails with an invalid-mode diagnostic without image operations or agent startup

#### Scenario: Provider by default
- **WHEN** the mode is unset and the provider settings select a protected installation, policy and proxy image
- **THEN** the session runs in provider mode with all provider requirements

#### Scenario: Policy cannot escalate itself
- **WHEN** workspace settings, `config.toml`, application state or commands request a broader policy or remove proxy variables
- **THEN** the running session keeps its operator-selected outer boundary

#### Scenario: Explicit offline operation
- **WHEN** an operator selects offline mode
- **THEN** all restricted platform, protected-installation, guard and qualification requirements apply
- **AND** the session cannot reach external services, including the OpenAI API

#### Scenario: Explicit provider or unrestricted operation
- **WHEN** an operator selects provider or unrestricted mode
- **THEN** the mode keeps its policy, authority, prerequisite and separate maintenance requirements
- **AND** failed restricted preparation never falls back to unrestricted networking

#### Scenario: Unrestricted keeps current behavior
- **WHEN** an operator selects `unrestricted`
- **THEN** the session has direct networking with the common launcher hardening, and a session container engine when the library holds an image, and needs no host Python, guard or qualification report

#### Scenario: Qualification is not an ordinary session
- **WHEN** `--hull-qualify` runs with no effective mode
- **THEN** it qualifies the default mode, `provider`, with its protected fixtures, as the launcher and every Python helper resolve it
- **AND** neither the operation nor its internal probe admits an arbitrary application command or bypasses enforcement

#### Scenario: Explicit mirror mode
- **WHEN** `HULL_JADE_NETWORK=mirror` is selected for a qualified installation
- **THEN** the session reports `network mode=mirror` and reaches approved dependency profiles through the confined mirror
- **AND** the launch uses the restricted guard and no provider policy or authentication method

#### Scenario: Toolchains or workspace request mirror profiles in offline mode
- **WHEN** the effective mode is offline and a workspace or toolchain names mirror profiles
- **THEN** the session starts without the mirror, relay egress descriptor or external access

### Requirement: Mandatory inherited IPC enforcement
Restricted sessions SHALL admit native Linux and WSL2 x86_64 installations and Linux aarch64 guests on Apple Silicon Podman Machine, with usable Landlock ABI >= 3, using filesystem confinement plus an additional in-process seccomp filter installed before agent code. Restrictions SHALL survive descendants. The standard OCI seccomp profile and any active SELinux/AppArmor policy SHALL stay active; their enabled status alone SHALL NOT reject preparation, and compatibility with them SHALL NOT be guaranteed.

#### Scenario: Unsupported or blocked kernel features
- **WHEN** the ABI is below 3, the Landlock rules or the additional filter cannot install, or the syscall architecture is unsupported
- **THEN** startup fails before Codex, Bash, the relay or application initialization
- **AND** no privilege addition, weakened OCI profile, kernel change or unrestricted retry occurs

#### Scenario: Native approvals cannot remove confinement
- **WHEN** a session forks, execs, creates threads, or runs with `HULL_JADE_YOLO` or Codex's own sandbox disabled
- **THEN** all agent-controlled descendants keep both enforcement layers and cannot acquire unfiltered external peers

#### Scenario: Active security modules
- **WHEN** native Linux reports SELinux or AppArmor enabled
- **THEN** preparation evaluates actual enforcement and local qualification without rejecting the enabled status alone
- **AND** a policy denial stops preparation without disabling modules, relabeling or adding privileges

#### Scenario: Native Apple Silicon guest
- **WHEN** a Linux aarch64 guest on Apple Silicon provides usable Landlock ABI 3 or later and permits both enforcement layers
- **THEN** the guard applies both enforcement layers before starting agent code
- **AND** descendants retain confinement and the existing OCI and Linux security policies remain active

### Requirement: Client compatibility does not establish enforcement
Provider mode SHALL set consistent uppercase and lowercase HTTP/HTTPS proxy values pointing at the loopback relay, with a narrow loopback `NO_PROXY`, and SHALL clear conflicting inherited and image proxy variables. Unsetting or ignoring them SHALL NOT create a direct route. TLS trust SHALL follow the opt-in host CA contract.

#### Scenario: Client bypass and incompatible transport
- **WHEN** a command clears proxy variables, uses a wildcard bypass or requires an unsupported transport
- **THEN** direct egress still fails and no direct fallback or TLS relaxation occurs

#### Scenario: Codex client through the relay
- **WHEN** Codex sends HTTPS requests, streamed responses or WebSocket traffic in provider mode
- **THEN** the traffic uses CONNECT through the relay with certificate verification enabled, or the incompatible transport fails closed and is documented

#### Scenario: Host CA off and on
- **WHEN** provider mode runs with host CA trust unset and then enabled with `1`
- **THEN** the first run has no host CA mount or wrapper CA variables
- **AND** the second has only the read-only bundle at `/hull-home/ca/bundle.pem` and the four CA variables pointing there

### Requirement: Separate OpenAI authentication profiles
Provider mode SHALL require a named protected profile. `openai-api` SHALL allow only `api.openai.com:443`. `openai-account` SHALL authorize only the measured hosts for ChatGPT sign-in without a browser callback, token refresh, model use and the OpenAI documentation MCP server. The explicitly selected extension `openai-api-docs` SHALL add only the measured documentation MCP hosts to `openai-api`. Wildcards SHALL NOT be used; other providers SHALL need separately named profiles.

#### Scenario: API profile
- **WHEN** `openai-api` is selected
- **THEN** only `api.openai.com:443` is reachable, and account login and unrelated feature hosts are denied

#### Scenario: Account profile inventory
- **WHEN** `openai-account` is selected
- **THEN** exactly its measured, dated host list (`auth.openai.com`, `chatgpt.com` and `developers.openai.com`, on 443) is reachable
- **AND** the inventory records the Codex version and the source documentation date

#### Scenario: Browser-callback sign-in remains unsupported
- **WHEN** a user starts the ChatGPT browser sign-in that needs a host browser to reach a callback port in the container
- **THEN** no port is published and no host-network exception is added
- **AND** documentation names the supported sign-in methods, such as device-code login or an API key

#### Scenario: API key reaches only the API profile
- **WHEN** a provider session uses `openai-api` or `openai-api-docs` and the host sets `OPENAI_API_KEY`
- **THEN** the key is passed to the container by name
- **AND** `openai-account`, operator-defined profiles, offline and unrestricted sessions receive no API key from the wrapper

#### Scenario: Extra variables cannot carry the key to another method
- **WHEN** `HULL_JADE_ENV_VARS` lists `OPENAI_API_KEY` in a provider session using `openai-account`
- **THEN** the name is skipped with a notice
- **AND** in an unrestricted session the listed key is forwarded by name

#### Scenario: Documentation MCP with an extension profile
- **WHEN** an operator selects `openai-account` or `openai-api-docs` and the shared configuration declares the OpenAI documentation MCP server
- **THEN** the MCP server starts through the relay and reaches only the measured documentation host, in addition to the sign-in or API hosts
- **AND** other remote MCP servers stay denied

#### Scenario: Base profiles stay unchanged and default
- **WHEN** an operator runs setup or uses `openai-api`
- **THEN** setup proposes `openai-account` for the account method and `openai-api` for the API method, `openai-api` denies the documentation host, and `openai-api-docs` requires an explicit `HULL_JADE_NETWORK_PROFILE` and its own qualification

### Requirement: Session-owned egress resource lifecycle
Proxy resources, setup channels, transport endpoints, configuration and local clients SHALL have unique recoverable session ownership under `io.hull-jade.*` labels. Setup failure SHALL stop launch and remove only owned resources. Cleanup SHALL share the launcher's bounded shutdown budget and preserve the primary exit status. Proxy failure SHALL leave outbound attempts closed without changing mode.

#### Scenario: Concurrent sessions and setup interruption
- **WHEN** sessions with different policies start concurrently or setup is interrupted after resource creation
- **THEN** identities remain distinct and cleanup removes only the interrupted session's resources

#### Scenario: Bootstrap fails after proxy setup
- **WHEN** confinement or descriptor validation fails after the session proxy exists
- **THEN** no agent code runs, the failure status is preserved, and only owned resources are removed within the shutdown budget

#### Scenario: Proxy failure
- **WHEN** the proxy becomes unavailable during a mirror or provider session
- **THEN** later outbound attempts fail and the agent receives no alternate network attachment

### Requirement: Credential-free local enforcement qualification
`--hull-qualify` and an eligible protected managed restricted launch needing fresh evidence SHALL run a bounded credential-free gate through the production launch and guard path and write a protected report. The qualified code identity SHALL include `launcher/core.sh` and `agent/launcher.sh`. Required denial checks SHALL have positive controls or show enforcing syscall rejection; missing fixtures, skipped checks, unrelated connectivity failure, or unavailable transport evidence SHALL fail qualification.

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
- **THEN** a protected managed launch qualifies on the new boot before application execution, and a direct manual launch requires `--hull-qualify` for that boot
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

### Requirement: Agent-neutral shared sandbox components
The shared `launcher/`, `network/` and `setup/` components and shared tests, including the compiled guard, `tests/test_launcher.py` and `tests/fake_podman.py`, SHALL contain no agent identifiers. They SHALL stay byte-identical to the reference copies in `hull-core`, checked by the unchanged `tests/test_alignment.py` and the per-agent SHA-256 manifest. In-container paths, the guard name and the multiplex protocol marker SHALL be agent-neutral. Host-visible images, labels, variables and installation paths SHALL come from the profile.

#### Scenario: Shared component contains an agent identifier
- **WHEN** a shared launcher, network or setup file contains an identifier declared by the profile outside the documented allow-list
- **THEN** the credential-free alignment check fails

#### Scenario: Shared component differs from the reference
- **WHEN** a copied shared file differs from its SHA-256 recorded for the reference tag, or `diff -r` against a sibling `hull-core` checkout at that tag reports a difference
- **THEN** the credential-free alignment check fails

#### Scenario: Unlisted file in a shared directory
- **WHEN** `launcher/` contains a file that the manifest does not list
- **THEN** the reference-copy check fails naming the file

#### Scenario: Two wrappers on the same host
- **WHEN** Codex and another wrapper run restricted sessions or qualification concurrently
- **THEN** each creates, inspects and cleans up only resources carrying its own labels and image names

### Requirement: Evidence and common contract documentation
Documentation SHALL map N01–N14 and C01–C12 to implementation and acceptance, publish the mode and profile contract and the five-wrapper parity table, and date and version the endpoint inventories. `docs/validation.md` SHALL separate synthetic enforcement, real-rootless bypass checks and operator-run authenticated checks. Untested checks SHALL be recorded as unavailable, and automated tests SHALL NOT use real credentials.

#### Scenario: Provider profile readiness
- **WHEN** a profile is declared verified for a Codex version
- **THEN** operator-run evidence covers login, token refresh, streaming, long-lived requests, supported WebSockets, CA behavior, shell and YOLO modes
- **AND** credential-free tests separately cover DNS/UDP/IPv6, direct IPs and ports, deceptive hosts, redirects, host/LAN/metadata, administration, concurrency, leftover delegation opt-in rejection, containment of the session container engine and its nested containers, failure closure and cleanup

#### Scenario: Authenticated check unavailable
- **WHEN** a real API key or account check has not been run by the operator
- **THEN** it is recorded as unavailable and no provider verification is claimed, while mandatory enforcement tests are not waived

#### Scenario: User reviews limits
- **WHEN** a user reads the network documentation
- **THEN** it explains that allowed services can receive session data, provider-hosted tools are outside local filtering, and runtime filtering does not constrain host-side image pulls or builds

#### Scenario: Parity table
- **WHEN** a reader compares the five wrappers
- **THEN** `docs/network-contract.md` here and in `hull-core` show the same Codex row, with authenticated compatibility recorded as pending until the operator checks run

### Requirement: Private runtime hierarchies admit only verified read-only masks
Before agent code runs, the restricted bootstrap SHALL reject every nested mount below `/tmp`, `/run` and `/var/tmp`, except the engine metadata file `/run/.containerenv`, the provider runtime `/run/hull-egress` and `/run/secrets` when it is a `tmpfs` whose per-mount options are read-only. Provider proxies and qualification gate containers SHALL also receive the read-only `/run/secrets` mask.

#### Scenario: Read-only secrets mask
- **WHEN** a restricted session starts with the read-only tmpfs mask at `/run/secrets`
- **THEN** the bootstrap accepts the layout and Codex starts

#### Scenario: Writable secrets mount
- **WHEN** `/run/secrets` is a writable mount, for example the engine default without the mask
- **THEN** startup stops with the nested private IPC mount diagnostic before agent code runs

#### Scenario: Other nested mount
- **WHEN** any other host or tmpfs mount appears below `/tmp`, `/run` or `/var/tmp`, read-only or not
- **THEN** startup stops before agent code runs
