# Network policy contract

Status: ported by the `add-network-egress` and `add-container-setup` changes.
Restricted modes, guided setup and the managed launcher are implemented and
verified with synthetic and real rootless runtime suites; the authenticated
OpenAI checks are operator-run and recorded separately in
[the validation record](validation.md). Setup is described in
[docs/setup.md](setup.md).

The durable contract is [network-egress](../openspec/specs/network-egress/spec.md),
with [host-ca-trust](../openspec/specs/host-ca-trust/spec.md) and the session,
isolation, delegation and image specifications in `openspec/specs/`.

## Reference and intentional differences

The shared components are copied unchanged from `sandbox-container` at tag
`sandbox-ref-57` (commit `f09d90b3e4d3a397a811429db69a77bbf476b805`):

- `network/` (except the build output `network/bin/`);
- `setup/`;
- `launcher/` (the launcher core `launcher/core.sh`);
- the shared tests listed in that tag's `tests/test_alignment.py`.

The unchanged `tests/test_alignment.py` fails on a profile identifier (`codex`,
`openai`) in a shared file and checks the wrapper against the profile.
`tests/test_reference_copy.py` holds the SHA-256 of every copied file and fails
on a changed, missing or extra file. A defect in a shared file is fixed in
`sandbox-container` first and then copied; this repository never carries a
fork. [network/README.md](../network/README.md) is part of the copy and
describes the shared mechanism in agent-neutral terms.

Intentional differences are limited to per-agent files:

| File | Codex value or behavior |
| --- | --- |
| `agent/profile.json` | `codex-container`, prefix `CODEX_CONTAINER`, labels `io.codex-container.*`, images `localhost/codex-cli`, `localhost/codex-egress`, `localhost/codex-guard-toolchain`, home `/codex-home`, command `codex`, `CODEX_HOME`, `CODEX_YOLO`, no shared host directories |
| `agent/policies/default.json` | `openai-api`, `openai-account` (with the documentation MCP host) and the `openai-api-docs` extension, revision `openai-2026-11-11-v1` |
| `codex-container.sh` | The shared thin entry script; only the wrapper name in its comment differs |
| `agent/launcher.sh` | Codex profile values for the core; `CODEX_YOLO` → `--yolo`; protected `--no-daemon -c sandbox_mode="danger-full-access"` in restricted modes and the ten `-c` optional-traffic overrides in provider mode; `OPENAI_API_KEY` only for `openai-api` and `openai-api-docs`; no executable temporary storage |
| `Containerfile`, `.containerignore` | Codex image; copies `network/relay.py`, `network/mux.py` and `network/revisions.py` |
| `tests/test_wrapper.py` (Codex's agent part), `test_setup_wrapper.py`, `test_runtime.py`, `test_network_runtime.py`, `network_tls_fixture.py`, `test_setup_runtime.py`, `run-runtime.sh`, `test_image_pins.py`, `test_reference_copy.py` | Codex names, synthetic Responses API fixture, OpenAI host inventories |

## Modes

| Mode | Agent access | Socket delegation |
| --- | --- | --- |
| unset or empty | `provider` (Codex's default); setup guidance without a protected installation or the saved provider settings | Rejected |
| `offline` | Own loopback, pipes and connected socket pairs only | Rejected |
| `mirror` (explicit or saved) | As offline, plus one preconnected channel to the read-only dependency mirror | Rejected |
| `provider` | As offline, plus one preconnected channel to an exact-destination proxy and the dependency mirror | Rejected |
| `unrestricted` (explicit only) | Ordinary runtime networking | Exact opt-in allowed |

A missing or empty mode selects `provider`; without the saved provider settings
it stops with setup guidance before engine queries and state creation, and a
managed empty override never restores the saved mode. Standalone qualification
uses the same default mode and fixed protected controls; it cannot launch an
arbitrary command. Maintenance consent never selects a mode.

Unknown modes fail before image operations. Restricted failures never retry
with unrestricted networking. Workspace and application settings, Codex's own
sandbox and approval settings, YOLO and shell mode cannot broaden the outer
policy. Restricted agents have no direct route, external resolver, UDP/QUIC,
host/LAN/metadata access or proxy administration access. Every agent container,
in every mode, drops all capabilities, enables no-new-privileges and has
verified memory, CPU and process budgets.

Restricted launches follow the shared launcher core's order: arguments; mode and
delegation; budgets and lifetime; engine verification; restricted platform
queries; state; CA; `network/session.py prepare`; image operations under the
maintenance gate; the immutable image ID; `network/qualify.py check`;
`session.py start` and `agent-args`; owned create and start; `session.py stop`
within the remaining shutdown budget.

## Dependency mirror

Explicit `mirror` mode serves operator-approved read-only dependencies through
`http://127.0.0.1:18081/mirror/`. The trusted service opens verified HTTPS
connections to the configured repositories. Approved upstreams can see the
requested paths, allowed read headers and timing. Provider mode also offers
this endpoint and keeps its end-to-end CONNECT tunnels. Offline mode starts
without either channel. Codex cannot reach the OpenAI API in `mirror` mode;
the protected `--no-daemon -c sandbox_mode="danger-full-access"` applies there
as in the other restricted modes, without the provider-only overrides.

A nested container or build step uses `--network=host` to join the session
engine's network namespace and reach the confined listener. The private
profile library and upstream trust inputs stay in the operator's installation.

## Provider profiles

| Profile | Destinations | Status |
| --- | --- | --- |
| `openai-api` | `api.openai.com:443` | Synthetic coverage; real API key unverified |
| `openai-account` | `auth.openai.com:443`, `chatgpt.com:443`, `developers.openai.com:443` | Static inventory and documentation MCP revalidated with Codex 0.169.0 (2026-11-18). Account sign-in, request and refresh await operator verification. |
| `openai-api-docs` | `api.openai.com:443`, `developers.openai.com:443` | Extension of `openai-api`; same documentation MCP measurement |

`OPENAI_API_KEY` is forwarded only to provider sessions whose profile is
`openai-api` or `openai-api-docs`. Base profiles are exact (the shared policy
code refuses added hosts): the account method's hosts include the documentation
MCP host, while the API method's base stays exact and `openai-api-docs` is the
explicit extension; setup proposes only the base profiles. Revision
`openai-2026-11-11-v1` removed `openai-account-docs`; existing provider
installations requalify once. ChatGPT sign-in uses `codex login --device-auth`; the
browser callback is unsupported. Optional traffic (update checks, analytics,
feedback, OTEL export, connectors and remote plugins) is disabled with `-c`
overrides placed before the operator's arguments, which take precedence over
the agent-writable `config.toml`. Remote MCP servers in `config.toml` have no
disable control; the proxy denies them, except the OpenAI documentation MCP
under `openai-account` or `openai-api-docs`. Restricted launches also pass a
protected `--no-daemon`: the shared background server needs a Unix listener the
guard denies, and the flag keeps Codex from printing its embedded-mode notice.

## Limits

- The proxy binds the initial and retried TLS ClientHello server name
  (`tls-clienthello-sni-v2`) to the CONNECT host; TLS 1.2 renegotiation is
  encrypted and not inspected.
- It does not prove exclusive OpenAI application access: the HTTP `Host`,
  shared-service routing and provider-side forwarding stay opaque.
- Allowed services can receive data: an injected agent can send workspace data
  to an allowed host with an attacker's key or account. Only `offline` removes
  this.
- Provider-hosted tools such as web search run outside the local boundary.
- Image pulls and build `RUN` steps happen outside runtime filtering and need
  separate maintenance authorization.
- Qualification reports are local (`locally-qualified`); the release
  acceptance inventory is empty.

## Five-wrapper parity

The same row appears in `sandbox-container/docs/network-contract.md`.

| Wrapper | Contract adoption | Implementation | Real enforcement | Auth compatibility |
| --- | --- | --- | --- | --- |
| Sandbox (reference) | Reference (`sandbox-ref-57`, shared launcher core) | Guard, qualification, read-only dependency mirror (`mirror` mode) and guided setup integrated; session container engine for image toolchains, with systemd in nested containers, host Podman delegation removed; Windows entry on a Podman machine (WSL provider) with installer, offline, mirror and unrestricted modes; no provider mode (no authentication method); provider mechanics and the shared provider lifecycle covered by the fixture profile, with provider sessions through the fixture agent's own launcher and gate. macOS entry for rootless Podman Machine on Apple Silicon with a native aarch64 guard; bundled toolchain and mirror catalogs removed in favor of standalone toolchain repositories; templated concise README and six focused user guides rendered from `docs/templates/` | WSL ABI 3: all runner modes passed (2026-11-22); `sandbox-ref-29` to `sandbox-ref-31` runner modes in a nested `cgroupfs` engine passed except the recorded budget and explicit-limit tests, `sandbox-ref-32` and `sandbox-ref-33` modes from a session passed except the nested-engine cases, `sandbox-ref-34` all modes from a session passed except the nested-engine cases and the tests that need cgroup limits, and its engine case passed on the machine's engine (2026-11-24), `sandbox-ref-35` all modes passed natively, the terminal tests included (2026-11-25), `sandbox-ref-36` the unit discovery, default, network, qualification, setup and setup runtime modes passed natively, the terminal tests included, and the engine started without a capability error (2026-11-26), `sandbox-ref-37` working-session unit discovery, host unit suites and Python 3.9.25 host-module sweep passed with runner modes unavailable in the session (2026-11-29, native WSL follow-up pending), `sandbox-ref-38` working-session unit discovery, host unit suites and Python 3.9.25 19-module sweep passed with runner modes unavailable in the session (2026-11-30, native WSL follow-up pending); Podman machine on Windows: validation script passed on both PowerShell editions (2026-11-21) and on 5.1 with the session engine (2026-11-24), nested systemd: runtime and qualification modes passed on the machine's engine (2026-11-26), `sandbox-ref-37` pre-fix (`3d6f264`) mirror setup/verify/live/nested-systemd/DNF/offline checks and PowerShell 7 validation script passed (2026-11-28, PowerShell 5.1 follow-up pending), `sandbox-ref-38` (`c140b41`) `--container-install` refresh in `mirror` mode, `go-public` (`sumdb` `https://sum.golang.org/`, narrow `module_prefixes`) `--container-mirror add`/`verify`, live `go get github.com/google/uuid` (`v1.6.0`) with `GOSUMDB=sum.golang.org` intact and unapproved `go get github.com/pkg/errors` (`403 Forbidden`) passed (2026-11-30, `tools/mirror-validate.ps1` on PowerShell 5.1 and 7 follow-up pending); native Linux (Rocky 9, Podman 5.8.0, `systemd` with `memory` and `pids`, no IPv6): `sandbox-ref-34` engine budgets and offline engine sessions verified, `sandbox-ref-35` every mode passed with the guarded terminal tests unavailable, and a terminal attached in an interactive session (2026-11-25), `sandbox-ref-36` the same modes as on WSL passed with the guarded terminal tests unavailable, and an unrestricted session started its engine without a capability error (2026-11-26), `sandbox-ref-37` pre-fix (`3d6f264`) mirror setup/live/nested-systemd/DNF/offline checks, `--qualification`, `--network`, `--setup-runtime`, `--guard`, default runtime, `shellcheck.sh` and `powershell.sh` passed and post-tag (`be37568`) `shellcheck.sh`, `powershell.sh` and `mirror-validate.sh` (`22/0/0`) passed (2026-11-29 to 2026-11-30, `sandbox-ref-38` runner and validator rerun pending). For `sandbox-ref-39`, working-session launcher, setup, network and toolchain suites passed. For `sandbox-ref-41`, working-session qualification, session, launcher, setup and alignment suites passed with SELinux disabled, and on Apple Silicon with SELinux `Enforcing` offline setup passed peer readiness and the TCP/UDP controls but failed the Unix positive controls (2026-12-01). For `sandbox-ref-42`, working-session qualification, session, launcher, setup and alignment suites and a real Podman Unix fixture smoke passed with SELinux disabled, and on Apple Silicon with SELinux `Enforcing` offline setup passed the Unix positive controls but the guarded probe failed on an x86_64 syscall number (2026-12-01). For `sandbox-ref-43`, working-session qualification, session, launcher, setup and alignment suites passed with SELinux disabled, and on Apple Silicon with SELinux `Enforcing` offline setup passed qualification but the smoke session crashed on a `map` denial for the installed guard (2026-12-01). For `sandbox-ref-44`, working-session qualification, session, launcher, setup, toolchain and alignment suites, ShellCheck and a real Podman smoke with staged `ro,Z` copies passed with SELinux disabled, and on Apple Silicon with SELinux `Enforcing` offline setup with labels, a session writing its configuration and an added `node24` toolchain passed, while the refusal after `restorecon -F` named the guest release path as its setup step (2026-12-01). For `sandbox-ref-45`, working-session launcher, wrapper, macOS launcher and alignment suites and ShellCheck passed, and on Apple Silicon with SELinux `Enforcing` the refusal after `restorecon -F` named the Mac setup step, while mirror setup failed on a proxy `read` denial in the unlabeled session directory (2026-12-01). For `sandbox-ref-46`, working-session launcher, wrapper, macOS launcher, qualification, setup, session, toolchain and alignment suites and ShellCheck passed, and on Apple Silicon with SELinux `Enforcing` mirror setup, an approved npm mirror read with `403` controls and a blocked direct request, and a session with an image toolchain and its container engine passed (2026-12-01). For `sandbox-ref-47`, working-session macOS launcher, setup, launcher, wrapper and alignment suites and ShellCheck passed, and on Apple Silicon with SELinux `Enforcing` the managed macOS command installation, session launch from a moved checkout, refusal of an unrelated command file, and `current` update passed (2026-12-01). For `sandbox-ref-48`, working-session toolchain, launcher, wrapper, setup, engine, session, qualification, macOS launcher, mirror, propagation, image-pin and alignment suites, Rocky 9 Python 3.9.25 checks and ShellCheck passed with SELinux disabled (2026-12-01). For `sandbox-ref-49`, working-session toolchain, mirror, launcher, wrapper, setup, validator, propagation, alignment and full Docgen Python 3.12 / host Python 3.11.2 (with real npm and Git) / Rocky 9 Python 3.9.25 suites and ShellCheck 0.11.0 passed with bundled catalogs removed (2026-12-02). For `sandbox-ref-50`, working-session `test_render_docs` (7/7), `test_propagate` + `test_adoption_run` (40/40), host `test_alignment`/`test_image_pins`/`test_agent_profile` (55 passed, 3 skipped), Docgen Python 3.12 suite (359 passed, 1 skipped), Rocky 9 Python 3.9.25 suite (228/228), and ShellCheck 0.11.0 passed with templated user docs rendered across reference and sibling previews (2026-12-02); `tools/powershell.sh`, native WSL/Linux runner modes, `tools/mirror-validate.{sh,ps1}`, Windows PowerShell 5.1/7 validation and Apple Silicon `libkrun` SELinux `Enforcing` follow-up are pending. For `sandbox-ref-52`, the working-session unit discovery, serially and through the new parallel runner, and the launcher, wrapper, setup and runner suites on Docgen Python 3.12 and Rocky 9 Python 3.9.25 passed with test code changes only, the serial launcher tests taking 374 s instead of 763 s (2026-12-02); native WSL/Linux `--wrapper` and `--setup` follow-up pending. For `sandbox-ref-53`, the working-session `--network` mode, with provider sessions through the fixture agent's launcher and gate and the shared lifecycle cases, passed except the `cgroupfs` budget and resource-exhaustion cases, and `--qualification` passed after the runtime installations gained `launcher/macos/guest.py` (2026-12-02); native WSL/Linux serial runs pending For `sandbox-ref-56`, operator smoke passed on Apple Silicon and Windows 11. For `sandbox-ref-57`, the Apple Silicon operator smoke passed with host CA import enabled, and all three new CA staging regression cases passed in the working session. | Not applicable |
| Claude | Adopted `sandbox-ref-38`: shared launcher core | Shared launcher core, mandatory bootstrap, multiplexed proxy (v2), read-only dependency mirror (`mirror` mode and `/mirror/` in `provider` mode) and guided setup integrated; session container engine for image toolchains, with systemd in nested containers, host Podman delegation removed; Windows entry on a Podman machine (WSL provider) with installer and every network mode | WSL ABI 3: all runner modes passed on `sandbox-ref-28` (2026-11-22); `sandbox-ref-34` modes from a Claude session with its engine passed except the nested-engine cases and the tests that need cgroup limits, and the engine and setup runtime cases passed on the machine's engine (2026-11-25), `sandbox-ref-35` unit discovery, guard, network, feasibility and setup runtime modes passed natively, the terminal tests included, with the interrupted-creation case passing alone after timeouts in the full network run (2026-11-25), and `sandbox-ref-36` unit tests of the changed files, setup, setup runtime, qualification and wrapper modes and the engine cases of the runtime and network suites passed natively, the other modes not rerun (2026-11-26); Podman machine on Windows: setup, account login, a Claude session and the validation script on both PowerShell editions passed (2026-11-22), the validation script on 5.1 with the session engine (2026-11-24), and `sandbox-ref-37` (`ec80d88`) targeted PowerShell 7 validation passed including `tools/mirror-validate.ps1` (`24/0/1` with `provider` + `/mirror/` coexistence and nested Rocky 9/AL2023 DNF `gpgcheck=1`) and Claude CONNECT+`/mirror/` and `mirror` env isolation checks (2026-11-30); native Linux (Rocky 9, Podman 5.8.0, `systemd` with `memory` and `pids`, no IPv6): `sandbox-ref-35` unit discovery, guard, network, feasibility and setup runtime modes passed with the guarded terminal tests unavailable, and a terminal attached in an interactive session (2026-11-25); `sandbox-ref-37` working-session suites passed (2026-11-29); `sandbox-ref-38` shared manifest, alignment, build-context checks, host unit suites, full Python 3.12 unit discovery and Python 3.9.25 14-module sweep passed in the working session (2026-11-30), production WSL/Rocky 9 and Windows checks scheduled after closure | Account login, reuse and refresh passed; operator session with tool use passed (2026-11-11, `anthropic-account`); real-key API unavailable |
| Codex | Adopted `sandbox-ref-57`: shared launcher core | Shared launcher core, guard, multiplexed proxy, qualification, read-only dependency mirror (`mirror` mode, `/mirror/` in provider mode) and guided setup integrated; session container engine for image toolchains, with systemd in nested containers, host Podman delegation removed; Windows entry on a Podman machine (WSL provider) with installer and every network mode | WSL ABI 3: all runner modes passed on `sandbox-ref-28` (2026-11-22), and on `sandbox-ref-36` natively, the terminal tests and the engine cases included, with the shared and wrapper modes passing on a rerun after timing failures under load (2026-11-26); Podman machine on Windows: setup, device-code login, a Codex session, Codex's own sandbox in `unrestricted` and the validation script on both PowerShell editions passed (2026-11-22), the `sandbox-ref-36` smoke test pending (release risk); `sandbox-ref-37` (2026-11-30): unit and static checks in the working session passed; `sandbox-ref-38` (2026-11-30): shared manifest, alignment, build-context checks, host unit suites, full Python 3.12 unit discovery and Python 3.9.25 15-module sweep passed in the working session, runner modes, `tools/mirror-validate` and Windows checks pending after closure; `sandbox-ref-54` adoption from a Codex session (2026-12-03): `--wrapper`, `--qualification`, the default mode and `--network` (with Codex 0.169.0 against the synthetic Responses API) passed, load failures passing alone; the engine-image cases and setup with the engine qualification unavailable there (no nested engine); `sandbox-ref-55` adoption in a restricted `aarch64` session (2026-12-03): shared manifest/alignment/profile host unit checklist, Codex `test_setup_wrapper` (11/11), `docgen:1.0.0` Python 3.12.3 and Rocky Linux 9 Python 3.9.25 non-root unit runs (62 ran, 60 ok, 2 runtime skipped), Python 3.9 `py_compile`, render check and strict OpenSpec validation passed; runner modes, `shellcheck.sh` and `powershell.sh` unavailable offline without prepared images (WSL/Rocky 9 `adoption-run.sh`, Apple Silicon and Windows PowerShell 5.1 follow-ups pending); `sandbox-ref-57` adoption (2026-12-04): 48 host manifest/alignment/profile/installation checks, 12 setup wrapper checks, simulated account/API CA qualification, and Python 3.9 compilation passed. Live runner modes and lints were unavailable in the session. Native Linux, macOS and Windows checks are pending. See [validation](validation.md#adoption-of-sandbox-ref-57-2026-12-04). | Operator session with tool use passed (2026-11-11, `openai-account`; 2026-11-22 on Windows); refresh and real-key API checks pending; synthetic Responses API streaming and tool call passed |
| Antigravity | Adopted `sandbox-ref-38`: shared launcher core | Shared launcher core, guard, mux v2 and read-only dependency mirror (including Go `sumdb` and opt-in language catalog profiles) with provider CONNECT coexistence. Guided setup, qualification, a private engine for image toolchains with nested systemd, and all four network modes through the Windows entry. | WSL ABI 3: all runner modes passed on `sandbox-ref-28` (2026-11-23); Podman machine on Windows: setup, Google sign-in, an `agy` session with tool use, token reuse, the Gemini API key method with a dummy key and the validation script on both PowerShell editions passed (2026-11-23); `sandbox-ref-36` shared manifest, migration preflight and local synthetic suites recorded in the validation log, production checks scheduled after closure. `sandbox-ref-37` passed the shared manifest, a real Podman build-context fixture, credential-free wrapper tests and the Python 3.12 and Rocky 9 host-side suites in the working session (2026-11-30). `sandbox-ref-38` passed the shared manifest, alignment and pin suites (36), `test_dependency_mirror` with real npm (27), Python 3.12 unit discovery (644 ran, 551 passed, 91 skipped, 2 git-absent errors) and Rocky 9 Python 3.9.25 host-side suites (365 ran, 357 passed, 8 skipped) in the working session (2026-11-30). Prepared Antigravity runtime and host mirror checks are pending after closure. | Operator session with tool use passed (2026-11-11, `google-account`, policy `antigravity-2026-11-11-v2`; 2026-11-23 on Windows); refresh and real-key Gemini API checks pending; synthetic Gemini streaming and tool call passed |
| OpenCode | Adopted `sandbox-ref-38`: shared launcher core | Shared launcher core, guard (`abi3-seccomp-mux-v2`), multiplexed proxy (`MUX_PROTOCOL=2`) with read-only dependency mirror (`mirror` mode, `--container-mirror`, Go `sumdb` and opt-in language catalog profiles), qualification and guided setup integrated; private session container engine for image toolchains with nested systemd, host Podman delegation removed; Windows entry on a Podman machine (WSL provider) with installer and every network mode | WSL ABI 3: all runner modes passed on `sandbox-ref-28` (2026-11-23); Podman machine on Windows: setup, an OpenCode session with tool use (`openrouter-api`), native variables through `OPENCODE_CONTAINER_ENV_VARS` and the validation script on both PowerShell editions passed (2026-11-23); `sandbox-ref-37` shared manifest, alignment, static checks, build-context checks, host/docgen/Rocky 9 Python 3.9–3.12 synthetic suites passed in the working session (2026-11-30); `sandbox-ref-38` shared manifest, alignment, image pins, real-npm dependency mirror, mirror profiles and toolchains, Rocky 9 Python 3.9.25 mirror probes, proxy build-context probe, launcher, setup and unit discovery suites passed in the working session (2026-11-30), production WSL/Rocky Linux 9 and Windows checks scheduled after closure | Operator session with tool use passed (2026-11-11, `anthropic-api`; 2026-11-23 on Windows, `openrouter-api`); the `openai-api` and `opencode-zen` profiles pending; synthetic Chat Completions streaming and tool call passed |
| Pi | Adopted `sandbox-ref-38`: shared launcher core | Shared launcher core, guard, multiplexed proxy, qualification and guided setup integrated; private session container engine for image toolchains with nested systemd, host Podman delegation removed; Windows entry on a Podman machine (WSL provider) with installer and every network mode. Read-only dependency mirror in mirror and provider modes, with Go `sumdb` origins and opt-in language catalog profiles (`sandbox-ref-38`). | WSL ABI 3: all runner modes passed on `sandbox-ref-28` (2026-11-23); Podman machine on Windows: setup, a Pi session with tool use (`openrouter-api`), `PI_NPM_CACHE_SIZE` through `PI_CONTAINER_ENV_VARS` and the validation script on both PowerShell editions passed (2026-11-23); `sandbox-ref-36` shared manifest, alignment, static checks, OpenSpec merge preview and full non-runtime synthetic suites passed in the working session (2026-11-27), production WSL/Linux and Windows checks scheduled after closure. For `sandbox-ref-37`, reference-copy and alignment, synthetic wrapper and setup, mirror fixtures, and real Podman build-context probes passed in the working session (2026-11-30). Prepared runtime, live mirror and nested systemd/DNF checks are scheduled after closure. `sandbox-ref-38` passed the shared manifest, the mirror suite with a real npm client, the protected-release mirror catalog check, the Python 3.12 unit discovery (except two cases that need `git`, which passed on the host) and the Rocky 9 host-side suites in the working session (2026-11-30); its runner modes, host mirror validation with live `go get` and Windows checks are pending after closure | Operator session with tool use passed (2026-11-11, `anthropic-api`; 2026-11-23 on Windows, `openrouter-api`); the `openai-api` and `gemini-api` profiles pending; synthetic Chat Completions streaming and tool call passed |

## Port status

| Item | Status |
| --- | --- |
| Shared copy, identifier scan and byte identity | Done (`tests/test_alignment.py`, `tests/test_reference_copy.py`) |
| Shared suites, guard, mux, policy, feasibility, qualification, setup | Passed in the runner; see [validation](validation.md) |
| Wrapper integration, restricted runtime and setup acceptance | Passed; see [validation](validation.md) |
| Authenticated OpenAI checks | Operator-run, pending |
