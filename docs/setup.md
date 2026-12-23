# Interactive sandbox setup

The durable contract is [container-setup](../openspec/specs/container-setup/spec.md).
It is copied unchanged from `hull-core` at tag `hull-ref-22`
(`setup/`); Codex values come from `agent/profile.json`. The archived change
`openspec/changes/archive/<date>-add-container-setup/` retains the design, tasks
and delta specifications.

Setup is the mandatory first step for new users. Run
`bash ./hull-jade.sh --hull-setup` for routine installation, or
`bash ./hull-jade.sh --hull-advanced-setup` to choose every setting,
from a reviewed checkout as the non-root Linux/WSL user who will use the
sandbox. Podman and its rootless dependencies must already be installed. Host
Python 3, Bash and GNU coreutils are also required. Both setup commands need
terminal stdin/stdout and must be used alone; redirected answers and
combinations with launch flags or Codex arguments are rejected. Help is always
available through `--hull-help` without loading preferences or using Podman.

## Choices and preparation

Use `--hull-setup` for routine installation. Press Enter to accept a
default.

| Question | Default |
| --- | --- |
| Agent memory limit | `6g` |
| Agent CPU limit | `4` |
| Agent process limit | `1024` |
| Trust a host CA bundle? | `no` |
| CA bundle file, if trust is enabled | `/etc/ssl/certs/ca-certificates.crt` |

Invalid budget answers are explained and asked again (`0`, `-1`, `max` and
unitless memory are rejected, so a budget cannot be disabled). On macOS and
Windows, the host launcher asks about CA import before starting the Podman
Machine. When enabled, guest setup uses the imported system bundle and skips
the CA prompts above.

Basic setup selects Codex's `provider` mode with account authentication
(`openai-account`, or a compatible saved provider method on rerun) and enables
Codex permission bypass (`HULL_JADE_YOLO`). On a fresh installation, basic setup
uses shared state, the current workspace and the default installation, command
and runtime paths. On rerun, basic setup proposes the fixed resource and CA
defaults above, selects `provider` and `HULL_JADE_YOLO`, and reuses applicable
defaults for omitted choices such as installation location, state, provider
method and session lifetime. It checks explicit, saved and default Unix
endpoints for a verified same-host rootless Podman service; if none works, it
stops with guidance instead of enabling a service or falling back to
unrestricted networking. Basic setup displays the effective plan and applies it
directly, refreshing prepared images and recompiling the guard where
applicable, and skips the optional login prompt (reusing existing credentials
or printing pending login instructions).

Run `--hull-advanced-setup` to choose networking (`offline`, `mirror`,
`provider`, `unrestricted`), account/API authentication (`openai-account` or
`openai-api`), shared/fresh isolated state, permission bypass (`HULL_JADE_YOLO`),
worktree scope, agent budgets and session lifetime, host CA trust,
installation/command/egress paths, Podman endpoint, refresh/apply confirmation
and optional account login. Fresh advanced setup defaults to `provider` with
account authentication, shared state, ordinary Codex approvals, current
workspace only, budgets `6g`/`4`/`1024`, lifetime `0` and CA trust off; reruns
propose the saved choices, including a previously selected `offline` or `mirror`
mode. On Windows and macOS, advanced path prompts identify paths inside the
Linux machine.

The managed launcher applies the saved network choice. A direct invocation with
`HULL_JADE_NETWORK` unset or empty selects `provider`; without a
protected installation or the saved provider settings it stops with setup
guidance before engine queries or state creation. Setup is never started
automatically. An explicit empty network override on a managed invocation also
selects `provider`, never the saved mode; remove the override to use the saved
choice. Offline and mirror modes cannot reach the OpenAI API.

Network access also offers `mirror`, for operator-approved read-only
dependencies through the trusted mirror ([Dependency mirror
profiles](#dependency-mirror-profiles)). It asks for no authentication, and on
first use in a protected installation setup asks to acknowledge that approved
mirror upstreams can see the requested paths and timing; declining stops basic
setup or returns advanced setup to the network choices. Mirror and provider
setup prepare the egress service with the protected mirror modules and their
trust and qualification inputs.

Offline, mirror and provider networking need a same-host Unix Podman service.
Before prompting in advanced setup, setup checks, without changing anything,
whether a service answers at `CONTAINER_HOST`, at the saved endpoint or at the
default endpoint, and whether a usable systemd user manager
(`systemctl --user show-environment`) could start the user `podman.socket`.

In a Podman machine distribution on WSL both checks succeed only inside the
PID and mount namespaces of the machine's systemd, where the Windows entry runs
setup ([Windows with Podman machine](#windows-with-podman-machine)). In a plain
`wsl.exe` shell of that distribution neither succeeds. When neither check
succeeds, basic setup stops with guidance to make a service available (or use
`--hull-advanced-setup`), while advanced setup offers only unrestricted
networking:

- it explains why, and asks `Continue with unrestricted networking?`, which
  defaults to no;
- it saves the local engine as the launch endpoint;
- it skips the endpoint question.

A saved offline, mirror or provider mode is never changed silently: basic setup
refuses to replace it with unrestricted, and advanced setup states that it
cannot be kept and asks for the same confirmation. Declining ends setup without
changes. To keep a restricted mode, make a service available first, then rerun
setup:

- start a foreground `podman system service` with a private runtime directory;
- or set `CONTAINER_HOST` to the `unix://` endpoint of an existing same-host
  service.

The setup plan lists all four budget and lifetime values (`Agent memory limit`,
`Agent CPU limit`, `Agent process limit` and `Session lifetime in seconds`).
They are saved in schema 3 preferences and
supplied by the managed launcher as `HULL_JADE_MEMORY_LIMIT`,
`HULL_JADE_CPU_LIMIT`, `HULL_JADE_PIDS_LIMIT` and
`HULL_JADE_RUN_TIMEOUT` unless those are exported. Smoke and
qualification use the saved values. To change a saved budget or lifetime, rerun
setup (`--hull-advanced-setup` for lifetime or custom settings). A managed
restricted launch qualifies an exported override before starting the session.
For a direct manual launch, run `--hull-qualify` with the same override.
Preferences saved by an earlier release are upgraded. Schema 1 gets the
default budgets, and schemas 1 and 2 lose the removed host Podman delegation
settings. Saved
preferences that still enable delegation stop every managed launch with
guidance to rerun setup, which states that delegation was removed and that
image toolchains replace it, and saves the preferences without it.

Setup smoke, qualification and optional login run in a private temporary
workspace, never in the directory from which setup was started. Ordinary
launches refuse sensitive workspace roots such as `/`, your home, system
directories and WSL drive roots unless exact
`HULL_JADE_ALLOW_UNSAFE_WORKSPACE=1` is set.

Operators can still invoke a manually prepared wrapper with explicit `offline`,
`provider` or `unrestricted` mode. All existing prerequisites, protected paths,
qualification and authority checks apply. Image maintenance additionally
requires exact `HULL_JADE_MAINTENANCE=1`; that consent alone does not select
a mode. Help and standalone setup/qualification retain their own dispatch checks.
Standalone `--hull-qualify` qualifies the same default mode when no mode
is set and can run only fixed controls, never a supplied application command.

An unset or empty `HULL_JADE_NETWORK` selects `provider`, Codex's
default. Without a protected installation or the saved provider settings, the
launch stops with setup guidance; managed launchers supply the saved mode and
settings. Install the updated protected wrapper through setup, or update and
requalify a manual restricted installation: changing the entry script, the
shared launcher core `launcher/core.sh` or the agent part `agent/launcher.sh`
invalidates the old qualification identity. Activation and last-working-release
rollback are unchanged.

Provider mode authorizes CONNECT hostname/address and requires matching SNI in
the initial TLS ClientHello, and in the retried ClientHello after a TLS 1.3
HelloRetryRequest, before forwarding client bytes. TLS 1.2 renegotiation is
encrypted and not inspected. It preserves
end-to-end certificate verification. ECH (including GREASE), missing/malformed or
different names and inspection timeout/overflow fail closed. Encrypted HTTP
Host/authority, shared-service routing and provider forwarding remain opaque;
this does not guarantee exclusive access to OpenAI applications. Allowed
services can still receive session data.

The setup plan names the provider profile used for remote inference.
For the destinations allowed by each profile, see the README. Scripts that drive
the setup prompts should omit the former provider acknowledgement answer.

The candidate image and protected release must both implement
`tls-clienthello-sni-v2`; missing/old enforcement identity fails readiness before
agent startup and candidate activation. Deploy matching code and image together.
Unsupported clients require a supported non-ECH configuration; failures never
trigger unchecked tunneling. A rollback to a historical release also removes
this guarantee; use offline mode if the stronger boundary is required until a
compatible candidate passes. Existing maintenance consent and rollback remain
in force.

Restricted modes admit native Linux and WSL2 x86_64 with usable Landlock ABI >= 3,
rootless same-host Unix Netavark/Podman >= 4.9 and standard OCI seccomp, followed
by mandatory local qualification. There are no exact kernel pins or server upper
bounds. Enabled SELinux/AppArmor is permitted without guaranteeing compatibility;
denials stop preparation while policies stay active. Setup diagnoses missing
Podman, UID/GID mappings/helpers, runtime directories and unsupported engines.
Fix those host prerequisites separately. Setup never installs host packages,
uses sudo, edits subordinate-ID mappings, enables lingering, changes WSL init,
disables security policy or silently selects unrestricted networking.

When the verified engine reports SELinux enabled
(`podman info --format '{{.Host.Security.SELinuxEnabled}}'`), the plan lists each
planned state directory, the toolchain library, existing toolchain state
subdirectories under `<shared_dirs_base>/.config/hull-toolchain-state`, and any
existing guest cache roots (`${XDG_CACHE_HOME:-$HOME/.cache}/hull/projects` and
`${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror`)
that confined containers cannot use yet:
`label for container use (SELinux, container_file_t:s0, recursive): <path>`.
A directory needs no label when it already has the shared container label or
lies on a filesystem mounted with a fixed `context=` option, such as the Podman
machine's host share on a Mac. Applying the basic plan or approving the advanced plan covers the listed labels. After preparing the state directories, setup creates a missing
library, labels each listed directory with `chcon -R -t container_file_t -l s0`
and reports `Labeled for container use (SELinux): <path>` among the persistent
preparation effects. Per-session guest scratch mounts (`/hull-scratch`, ephemeral
home, profile `scratch_dirs`, and `READONLY_STATE=1` scratch caches) use private
`:Z` labels at launch without touching host state, while shared project caches
and the trusted proxy-only mirror cache use `container_file_t:s0`. A failing `chcon` stops setup with its error. Setup also
labels its disposable smoke workspace, which it removes afterwards, and stages
any opted-in host CA bundle as a private `0400` copy in a labeled temporary
directory for `build-ca` image build secrets without relabeling the operator's
CA file. It never lists or labels an operator workspace, and host-sandbox control
directories (`machine.json`, `preferences.json`, `shared/mirrors/`, `shared/acl/`,
`shared/toolchains/`, and `shared/.agents`) remain excluded from writable state
mounts. `container_file_t` is a customizable
type in the targeted policy, so a plain `restorecon` keeps the labels. Rerun
setup after `restorecon -F` or a forced relabel of the operating system has
reset them; launches stop with that guidance until then.

Every agent container, in every mode, and every provider proxy drops all
capabilities and enables no-new-privileges. Setup smoke verifies zero capability
sets, no-new-privileges and the effective agent `memory.max`, `pids.max` and
`cpu.max` in every mode. Provider proxies additionally receive 256 MiB and 128
processes.
Setup adapts to the cgroup v2 controllers the rootless engine delegates
(`podman info --format '{{.Host.CgroupControllers}}'`). Reported controllers
count as delegated only with the `systemd` cgroup manager
(`{{.Host.CgroupManager}}`): a rootless `cgroupfs` engine, such as a Podman
machine on WSL, reports every controller and applies none, so the plan prints
`enforced agent budgets: none` and names the `cgroupfs` manager. A budget whose
controller is not delegated is not enforced: the setup plan, the smoke and every
launch name it, and setup continues without asking. Without `pids`, the process
budget falls back to a per-session process rlimit at the saved value, set by
the session's first process, when the engine kernel
(`podman info --format '{{.Host.Kernel}}'`) is Linux 5.14 or later. The plan then prints
`agent process budget enforced through the process rlimit (1024 tasks of the session user, threads included)`,
and the smoke compares the effective `Max processes` with the saved budget. On
older or unrecognized kernels the plan line names the reason the fallback was
not applied. Enforced budgets are still verified exactly, unenforced ones must
be absent, and the enforced set and the process-budget mechanism are bound into
restricted qualification. Without memory or process budgets an agent can
exhaust host memory or processes for your user; without a CPU budget it can
saturate every CPU. Provider proxy process budgets use the same fallback.
The installed wrapper verifies the effective limits and proxy hardening before
its smoke agent starts. An ignored delegated limit or an incompatible image
makes setup incomplete and preserves the previous working release. Setup never
adds privileges, changes host security policy or removes limits to proceed.

Before activation, setup runs `--hull-qualify` against its protected
candidate using fixed disposable IP/IPC/TLS controls and no real credentials.
Only a complete passing result is published atomically under the release's
private `qualification/` directory. A failed or interrupted candidate keeps the
previous release selected. Authentication remains a separate status.

Existing managed installations must rerun setup to adopt the new launcher.
On a cold machine boot or when the effective launch inputs change, managed
restricted launches run the gate before Codex starts or consumes input. An
eligible report is reused for matching inputs. Manually prepared installations
can invoke `--hull-qualify` alone with their explicit environment.

When host CA trust is enabled on SELinux, the confined identity probe receives
a private, labeled, read-only copy of the selected bundle. The report binds the
bytes read inside the probe. The temporary copy is removed after probing.

The toolchain library (`adopt-hull-ref-14`) changes the wrapper and adds
`setup/toolchains.py` to the installed and qualified code, so rerun
`--hull-setup` after upgrading. Setup does not manage toolchains: the
operator adds them with `--hull-toolchain`, and every session mounts the
library read-only at `/toolchains` (see [docs/toolchains.md](toolchains.md)).
`--hull-toolchain add` pulls digest-pinned images and downloads
SHA-256-pinned archives without maintenance consent, because it runs no code
while fetching; it never builds an image, and image builds keep requiring
`HULL_JADE_MAINTENANCE=1`. After it selects a new release, setup reruns
the check of each installed toolchain verified on another base image, with the
new runtime image, and prints `Re-verifying toolchains checked on another base
image: …` followed by one result per toolchain. A failed check does not fail
setup; that toolchain gets no default environment until
`--hull-toolchain verify <name>` succeeds. Setup checks nothing when every
toolchain was verified on the new base.

For the provider idle-channel fix, rerun setup from the updated reviewed checkout
and explicitly approve maintenance and image refresh so both the runtime and
proxy images contain the same updated multiplex receiver. Install the matching
protected release and let normal qualification regenerate reports for its changed
code and immutable image identities; an old report must not be copied or reused.
The guard ABI and mux wire version remain unchanged. Relaunch existing sessions:
their preconnected channel cannot be repaired after closure. The optional
`bash tests/run-runtime.sh --guard-idle` check documented in `network/README.md`
verifies reuse after a real 305-second pause without authentication. Rollback
uses the retained last-working release and its normal qualification checks;
the previous receiver still has the five-minute inactivity defect.

Reports bind kernel/boot, ABI, engine/backend/security artifacts, protected code,
immutable images, selected policy/profile, CA trust and hardening. Relevant changes
require requalification. Unobservable active LSM policy state forces a new gate
each ordinary launch rather than unsafe reuse. A failed gate or unavailable
required control blocks launch. Direct manual launches require an eligible
report, and unsafe report permissions cause refusal.
Setup distinguishes `locally-qualified` from an exact `release-measured` record.
Local success is not a claim about every native distribution, LSM or auth flow.

For restricted launch, setup verifies the selected same-host rootless Unix
service. `default` derives the socket from the current
`XDG_RUNTIME_DIR` (or `/run/user/<uid>`) on every invocation; an explicit
`unix:///absolute/socket` is retained literally. `local` is available for
unrestricted launch. When a restricted mode is chosen and
the saved endpoint is `local`, setup proposes `default` instead. TCP/SSH, named contexts and implicitly
remote engines remain unsupported. Bind/build paths must exist at their real
absolute paths on that same Linux host, including when running from a container.

When available, advanced setup can run `systemctl --user enable --now podman.socket`
after separate confirmation. This persistent user-service change gives no
session access to the socket. Without a working user manager, advanced setup
prints foreground `podman system service --time=0` instructions and stays
incomplete until an endpoint is verified. It does not leave a background daemon
or repair an administrator-owned `/run` directory. A service enabled before
later cancellation is reported and retained, since other clients may use it.

Basic setup displays the effective plan and then applies it, refreshing
prepared images and recompiling the guard where applicable. Advanced setup
offers separate refresh and apply questions before preparation. Builds and
pulls are host maintenance: their network traffic, including build-time package
downloads, is outside runtime egress filtering even when the chosen session
mode is offline. Maintenance authorization applies only to the preparation
commands in that setup run. It is not saved or enabled for subsequent ordinary
launches.

Every mode needs a runtime image; restricted modes also need the static guard
and its digest manifest. Provider additionally needs the immutable proxy image,
selected policy and private egress runtime directory. Advanced setup reuses
inspected artifacts when suitable and prepares missing ones from the existing
recipes. Compiler tools are installed only in the pinned toolchain image.
Compilation uses that immutable image without networking. Failed
recipe/package acquisition does not change pins automatically; resolve the
reported maintenance stage and rerun. Unrestricted mode skips the
guard/toolchain/proxy, and offline skips the provider proxy/authentication.

Every mode also gets the session container engine image, which every session
runs unless `HULL_JADE_ENGINE=0`. Setup builds it from
`launcher/engine/Containerfile` on a digest-pinned `quay.io/podman/stable` `-immutable` tag, with
no network access in the build, and tags it `<engine image>:setup-<release>`.
It reuses the previous engine image when the engine inputs (the Containerfile,
its configuration and entrypoint) are unchanged and no refresh was requested.
On every run, setup also derives the engine's seccomp profile from the engine
host's default profile (`podman info --format
'{{.Host.Security.SECCOMPProfilePath}}'`): the only change is that `sethostname`
and `setdomainname` are always allowed, so nested containers get their own host
name. The profile is written to `launcher/engine/seccomp.json` in the release,
and its SHA-256 is saved with the engine image ID; a changed host default
therefore gives a new profile and a new qualification identity.

`hull-ref-38` moved the egress transport to multiplex protocol 2 and the
guard to revision `abi3-seccomp-mux-v2`, and the runtime image now also copies
`network/revisions.py`. After updating, rerun setup with image refresh: a
stale runtime or proxy image, guard or qualification report fails closed
before the session starts.

### Dependency mirror profiles

Manage profiles from the host with `--hull-mirror list`,
`--hull-mirror add <name|profile.json>`, `--hull-mirror remove <name>`
and `--hull-mirror verify [<name>]`. Verification uses the trusted HTTPS
and address checks and reports the result for each upstream. The private library is shared across
wrappers at `${XDG_DATA_HOME:-$HOME/.local/share}/hull-mirrors` on native
Linux and standalone WSL, and at `~/.config/hull/shared/mirrors/` on the
macOS or Windows host with a managed Podman Machine. A catalog
name refers to a profile under the protected release's `setup/mirror-catalog/`.

An operator file uses JSON with `schema` set to `1`, a `name`, a `revision`,
a Boolean `default` and an `upstreams` array. Each upstream has an `id`, an
`ecosystem` and an HTTPS `base_url` directory prefix. A LAN repository also
lists its approved IP `addresses`. A Go upstream names its approved
`module_prefixes` and can declare an optional separate `sumdb` origin
(`{"base_url": "https://sum.golang.org/"}`, with optional LAN `addresses`). A
split repository can also list `artifact_bases`. Each
entry names one HTTPS `base_url` and can declare its own LAN `addresses`.
On native Linux and standalone WSL, keep these files in native protected
storage outside the workspace and state mounts, including the parent workspace
when worktree scope is selected. Through the Windows entry, operator profile
files may also live on a local Windows drive outside the workspace, widened
worktree, state and Windows entry directories. The desktop library stays in
the verified host sandbox root. A profile contains only routing information.

In a mirror-enabled session (`mirror` or `provider` mode), installed profiles
marked as defaults are selected in name order. A project can select other
installed profiles in `.hull-mirrors.json` at its workspace root. The file
contains a single `profiles` array. Selections from the file follow its array
order, with matching default toolchain declarations (`registries`) appended in
toolchain name order. The launcher keeps the first occurrence of each name,
warns about uninstalled names requested by `.hull-mirrors.json`, silently
omits uninstalled names declared only by toolchain `registries`, and reports
the selected revisions. Edits apply to subsequent sessions. Existing installed
catalog toolchains can be refreshed to pick up updated `registries` and `notes`
by rerunning `hull-jade --hull-toolchain add <name>`.

For DNF, configure a scenario repository with `baseurl` pointing to the
active local mirror URL and `gpgcheck=1`. Set `gpgkey` to the distribution or
operator signing key already trusted inside the target. Enable
`repo_gpgcheck=1` for repositories that publish signed metadata. Use only the
scenario repositories during the test. For example:

```ini
[scenario-rocky]
name=Rocky Linux 9 BaseOS through the dependency mirror
baseurl=http://127.0.0.1:18081/mirror/rocky9/baseos/
gpgcheck=1
gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-Rocky-9
```

Run `dnf --disablerepo='*' --enablerepo=scenario-rocky --refresh makecache`,
then use the same repository selection for package installation. A nested
Podman container or build step joins this session's network namespace with
`--network=host` and uses its already registered images with `--pull=never`.
For a split RPM repository, append the entire upstream base path to the
mirror URL. This keeps relative RPM paths inside the same local upstream
route while allowing only approved upstream artifact prefixes.

The catalog ships Rocky Linux 9 x86_64 BaseOS, AppStream and Extras under
`rocky9`. The `al2023` profile covers Amazon Linux `2023.12.20261120` on
x86_64. After installing it, use the `core` local route and append the
`/al2023/core/guids/<guid>/x86_64/` path from its catalog `base_url`.
When reviewing a new AL2023 release, retrieve its `mirror.list` for the
specific release and architecture, review the direct HTTPS prefix and the
linked RPM prefix, then update the catalog and test DNF and signatures with
that release. The runtime reads the pinned prefixes in the catalog.

The end-to-end DNF, Molecule and signed-package checks of the mirror are
reference-only: `hull-core` runs them, and its `tools/mirror-validate.sh`
and `tools/mirror-validate.ps1` run the mirror checks against this checkout.

The catalog also ships four opt-in (`default: false`) public language profiles:
`maven-central`, `pypi`, `npm` and `crates-io`. Add them by name with
`hull-jade --hull-mirror add <name>` and verify with
`hull-jade --hull-mirror verify`. Matching language toolchains in
the catalog declare these profile names in `registries` and print mirror
guidance when added.

With an active Maven upstream (`maven-central`), the launcher sets Maven 3.9's
`MAVEN_ARGS` to the generated settings path. To select it explicitly, pass
`mvn --settings /opt/hull-egress/client/maven-settings.xml`. The settings
apply to dependency and plugin repositories for the Maven invocation.

For PyPI (`pypi`), use the index origin root as `base_url` and approve any
separate wheel or source-distribution prefixes under `artifact_bases`. The
launcher sets `PIP_INDEX_URL` to the local `/simple/` route. The mirror
preserves the hashes and metadata attributes the client needs to verify and
select files.

For npm (`npm`), the launcher sets `npm_config_registry` and disables automatic
audit requests. Approve any separate tarball origin under `artifact_bases`.
Use a lockfile generated with the active mirror settings, or a lockfile whose
resolved URLs already point within its approved routes. Rejecting registry
write requests is part of the mirror policy.

For Cargo (`crates-io`), use `cargo --config /opt/hull-egress/client/cargo.toml fetch`.
The generated file selects the approved sparse index and replaces the default
crates.io source. Approve the crate download prefix under `artifact_bases`.

For Go, the generated environment uses one `GOPROXY` URL, with the checksum
database enabled (`GOSUMDB=sum.golang.org`). Because `module_prefixes` are an
explicit operator trust decision, Go is configured through an operator profile
rather than a wildcard catalog entry. Public `https://proxy.golang.org/` does
not serve `/sumdb/sum.golang.org/supported`, so declare `sumdb` pointing to
`https://sum.golang.org/`; the mirror then answers `/sumdb/sum.golang.org/supported`
locally with `200` and forwards verified checksum lookups for approved modules
to `sum.golang.org`. Corporate Go proxies that already serve
`/sumdb/sum.golang.org/` natively can omit `sumdb`. For `@v/list` and `@latest`
discovery probes on strict path-segment ancestors of an approved prefix (for
example `golang.org/@v/list` when `golang.org/x/text` is approved), the mirror
returns a local `404` without contacting any upstream. `probe_path` selects a
small approved module index when the first prefix is a broad host or org prefix:

```json
{
  "schema": 1,
  "name": "go",
  "revision": "1",
  "default": false,
  "upstreams": [
    {
      "id": "goproxy",
      "ecosystem": "go",
      "base_url": "https://proxy.golang.org/",
      "probe_path": "golang.org/x/text/@v/list",
      "module_prefixes": ["golang.org/x/text", "github.com/google/uuid"],
      "sumdb": {
        "base_url": "https://sum.golang.org/"
      }
    }
  ]
}
```

## Managed installation and launch

Default paths:

- Installation: `$HOME/.local/lib/hull-jade` on native Linux storage.
- Command: `$HOME/.local/bin/hull-jade`.
- Egress state: `$HOME/.local/state/hull-jade-egress`.
- Optional fresh isolated home: `$HOME/.local/share/hull-jade/home`.

Source may be on a Windows mount; installation, private state and executable
guard output need permission-enforcing native storage with protected ancestors.
Setup copies an explicit input manifest, never a whole checkout or credentials.

Every manifest input must have LF line endings. Bash cannot run a script with
CRLF line endings. Setup refuses an input that contains a carriage return,
names the file, and creates no release. The repository's `.gitattributes`
keeps scripts LF even when Git for Windows has `core.autocrlf=true`. However, a
clone made before that file existed keeps its CRLF working files. In such a
checkout without local changes, rewrite the files with LF:

```bash
git rm -r -q --cached . && git reset --hard
```

Cloning the repository again works too. `git add --renormalize .` does not
help: it fixes the index, not the working files.
Group/other-writable ancestors, unsafe existing modes and paths overlapping the
writable workspace/worktree/state are rejected without recursive repairs.
An existing safe flat manual installation can coexist with managed releases.
An absent installation directory is created with mode `0700`. An existing
caller-owned `0755` installation root is accepted without changing its mode:
installation code requires write protection, while credential/state directories
and managed releases retain their private permission checks. Invalid ownership
or inaccessible existing roots are diagnosed before maintenance confirmation.

Each `releases/<id>/` contains its runtime/setup/build inputs and private
versioned `setup.json`. `current` selects the active release. Setup holds
`.setup.lock` during preparation/activation and publishes the pointer only after
the candidate smoke check passes. A failed candidate is removed; the last
working release and credential state are preserved. Concurrent setup fails with
a busy message. Remove a stale empty `.setup.lock` only after confirming that
no setup process is active. An unrelated command file or reserved-path symlink
is never overwritten.

Use the absolute completion command, or add its directory to PATH yourself:

```bash
cd /path/to/my-project
"$HOME/.local/bin/hull-jade"
"$HOME/.local/bin/hull-jade" --hull-shell
"$HOME/.local/bin/hull-jade" --hull-setup
"$HOME/.local/bin/hull-jade" --hull-advanced-setup
```

Setup does not edit shell startup files. If the command directory is absent from
PATH, the plan and completion output
show a shell-quoted `export PATH=/absolute/command/directory:"$PATH"` command and
suggest adding that line to the appropriate shell startup file for persistence.
The managed command loads validated
non-secret JSON and execs the installed wrapper; preferences are never sourced
as shell code. It preserves current directory, stdin, arguments, terminal and
exit/signal handling. Settings provide defaults only for variables absent from
the environment. Explicit values, including empty values, take precedence and
must pass normal validation. A nonempty `CODEX_HOME` conflicts with an
isolated home; unset it deliberately rather than expecting setup to discard it.

The installation and command remain outside writable mounts on every managed
launch, including unrestricted mode. A future worktree parent containing them
is rejected with relocation guidance. Rerun setup to change saved workspace
scope, or invoke the installed wrapper directly for per-invocation choices.
The invoked command's own path is checked as well as the configured path,
including relative invocation, copied dispatchers and symlink aliases. A command
or alias inside the effective writable workspace/state is rejected before launch.
When setup changes the managed command path, it retires the previous owned
command after publishing the new one. A retirement/publication failure restores
the previous activation and leaves the previous command intact. The plan names
the command to be retired; unrelated files are never removed.

Existing dispatchers from before this path-check protocol are upgraded
atomically by setup. Such a dispatcher can still request help/setup, but normal
launch against the new helper fails closed until the upgrade. Run setup from the
updated checkout to install both matching components; no image refresh is needed.
Direct `hull-jade.sh` retains its existing environment-based behavior and
does not load a global configuration. Managed help bypasses preferences and
Python, including when preferences are corrupt. Setup rerun uses saved choices;
to repair invalid JSON, first review/restore the affected file or use a reviewed
checkout and a different installation root.

Rerunning from the installed command reconfigures that installed source version.
To install updated source, run setup from the reviewed updated checkout and
select the same installation root. Runtime images use distinct candidate tags;
proxy, engine and toolchain references are immutable IDs. An explicitly
authorized ordinary `--hull-build` still operates on the selected named runtime
image and is separate from setup's release transaction. Setup prepares runtime images through
the same build-only operation, so every image carries the `build-inputs-hash`
label that launches check; an image without a matching label is refused as
stale until it is rebuilt.

Shared host stores are not guaranteed backward-compatible across Hull upgrades.
All Hull wrappers on a host share the toolchain library (`hull-toolchains` and
host-saved recipe snapshots on macOS/Windows), dependency mirror profiles
(`hull-mirrors`), and project egress ACLs (`hull-acl`). Before upgrading Hull to
a new version, remove existing entries from each shared store; after upgrading,
reload them:

```bash
# Before upgrading Hull:
hull-jade --hull-toolchain list
hull-jade --hull-toolchain remove <name>
hull-jade --hull-mirror list
hull-jade --hull-mirror remove <name>
# In each project directory that defines ACLs:
hull-jade --hull-acl list
hull-jade --hull-acl remove <id>

# After upgrading Hull (run setup from the reviewed updated checkout):
hull-jade --hull-toolchain add <recipe.json>
hull-jade --hull-mirror add <profile.json>
# In each project directory that needs ACLs:
hull-jade --hull-acl add <rule>
```

On macOS and Windows, `--hull-toolchain remove <name>` also deletes the
matching host-saved recipe snapshot under `~/.config/hull/shared/toolchains/`.
Removing entries from these stores never touches wrapper credentials, project
files, or persistent toolchain state (`~/.config/hull-toolchain-state/` on
Linux/WSL, or `~/.config/hull/shared/.config/hull-toolchain-state/` on macOS and
Windows).

The first release whose session engine runs nested containers on the kernel's
overlay file system needs the toolchain image store rebuilt once. Earlier
releases wrote the store's layers for fuse-overlayfs, which containers/storage
records as `true` in `.images/storage/overlay/.has-mount-program` inside the
library. Before it prepares anything, setup checks that marker:

- With no installed toolchain listing an image, setup lists the deletion of the
  old store in its plan and deletes it after your consent, once no session
  engine uses it. The next image toolchain you add creates the store again.
- On macOS and Windows, with image toolchains installed, setup stops. Close the
  wrapper sessions, remove the dedicated machine (`podman machine stop hull`,
  then `podman machine rm hull` for the default machine name), and rerun setup:
  it recreates the machine and offers to restore the toolchains saved on the
  host. Everything inside the machine can be recreated this way, except local
  images: setup names the toolchains that use one, and the restore reports
  them. Build each of those images again in the new machine, for example with
  the kit that built it, and add the recipe that build writes with
  `--hull-toolchain add <recipe.json>`; then run `--hull-toolchain restore`
  again for the toolchains that require them.
- On native Linux, with image toolchains installed, setup stops and names them.
  Remove them with `--hull-toolchain remove <name>`, which the installed release
  still runs, rerun setup, and add them again with
  `--hull-toolchain add <recipe.json>`.

Until the store is rebuilt, `--hull-toolchain add`, `restore` and `verify`
refuse image toolchains, and sessions start their container engine without
the library's image store and warn. Rolling back to an earlier release keeps
working, because its engine reads the new store; its toolchain command marks
the store `true` again, though, so moving forward afterwards needs the rebuild
once more.

The previous release is retained. For rollback, stop setup updates, take the
same installation lock, inspect the previous release and its `setup.json`, then
atomically replace `current` with a symlink to that release. Alternatively run
the prior manual wrapper with its explicit environment. Never delete state to
roll back. Automatic pruning is not provided. A setup that does not activate
its candidate, because it failed, was cancelled or was interrupted, removes the
`setup-<release>` tags it created for that candidate (runtime, engine, proxy,
toolchain), including the tags it added to images it reused. It keeps every
other name of those images, and reports an image left without a name with
`podman image rm <id>`. Enabled user sockets and other
persistent effects remain and are reported; setup does not remove shared
engine resources or undo service enablement automatically.

Each wrapper owns its setup image IDs. Setup labels the proxy, engine and
guard toolchain images it builds with `io.hull.product=<wrapper>`, so different
wrappers on the same Podman engine get distinct immutable image IDs while
Podman still shares their underlying filesystem layers on disk. Multiple
releases of the same wrapper can still share an image ID when build inputs are
unchanged, and pre-migration installations built before this label existed may
still share an unlabeled image ID across wrappers until setup reruns (causing
`podman ps` to display another wrapper's tag for those older containers). Setup
records these images by immutable ID, so a launch always uses the image its
release recorded. To inspect the immutable image ID of each running container
and every tag naming an image:

```bash
podman ps --format '{{.Names}}  {{.ImageID}}'
podman image inspect --format '{{.RepoTags}}' <id>
```

Tags of older releases, of earlier runs that ended before the cleanup rule
above, or of killed runs can remain. Setup does not remove them on its own,
because an image may be in use by any installation root of any wrapper on the
same Podman engine. A `setup-*` tag can be removed by hand only when no release
names it and no release records its image ID, in every installation root of
every wrapper that uses that engine. Run the commands below where the
installations and their images are: on Linux and WSL as the user who ran setup,
and on macOS and Windows inside the machine (`podman machine ssh hull`). The
glob covers the default installation roots, `~/.local/lib/<wrapper>`; add
`<root>/releases/*/setup.json` for every other root, which the `installation=`
line of its managed command names. The commands change nothing: they print the
tags that can be removed, and stop when they find no release.

```bash
(
  files=(~/.local/lib/hull-*/releases/*/setup.json)   # add the other roots here
  [[ -f ${files[0]} ]] || { echo 'No setup.json found: run this where setup installed the wrappers.' >&2; exit 1; }
  keep=$(grep -hoE '"(image|image_id|proxy_image|engine_image|toolchain_image)": "[^"]+"' "${files[@]}" \
      | cut -d'"' -f4 | sed 's/^sha256://')
  podman images --format '{{.Repository}}:{{.Tag}}' | grep ':setup-' | while read -r tag; do
      id=$(podman image inspect --format '{{.Id}}' "$tag") && [[ -n $id ]] || continue
      grep -qxF -e "$tag" -e "${id#sha256:}" <<<"$keep" || printf '%s\n' "$tag"
  done
)
```

Remove each printed tag with `podman untag <tag> <tag>`. Untagging removes only
that name: an image left without names stays until `podman image rm <id>` or a
prune deletes it. Do not remove an image by ID with `podman image rm --force`,
which deletes it for every release or pre-migration installation that records it.

If rolling back across a command-path or dispatcher-protocol change, restore
the matching command/configuration as well; changing only `current` does not
recreate a retired command or adapt an older launch helper's interface.

## Windows with Podman machine

On Windows, setup runs from the checkout through the PowerShell entry, in an
interactive window:

```powershell
.\hull-jade.ps1 --hull-setup
.\hull-jade.ps1 --hull-advanced-setup
```

The entry checks `podman.exe`, `wsl.exe`, and LF endings on the required shell
scripts. It refuses to proceed while another Podman Machine is running. It
initializes the dedicated rootless WSL-backed `hull` machine if needed and
starts it with Podman, with stdin detached during machine operations. Use
`HULL_JADE_WINDOWS_MACHINE` to select another machine. The entry resolves
the WSL distribution and Linux user for that machine. The existing
`HULL_JADE_WSL_DISTRO` and `HULL_JADE_WSL_USER` overrides still
apply. The user's runtime directory `/run/user/<uid>` must be present and
writable in the distribution. If it was started directly with `wsl.exe`,
terminate that distribution with `wsl --terminate <distro>` and retry.

Setup runs `bash hull-jade.sh --hull-setup` (or
`--hull-advanced-setup`) as that user from the checkout's drive mount, for
example `/mnt/c/Work/hull-jade`. Overlapping wrapper sessions share the
machine. The last session releases its lease and stops the machine.

Setup runs through the checkout's `launcher/windows/enter.sh`. The machine runs
systemd, its user manager and the Podman service in PID and mount namespaces
of their own; its login shells enter them with `/usr/local/bin/enterns`.
The helper enters them the same way:

- `sudo -n nsenter --target <systemd> --mount --pid`, then `sudo -n -u <user>`
  back to the user;
- the environment crosses `sudo` in a private file under `/run/user/<uid>`,
  which the inner part reads and removes;
- the working directory, the terminal and the exit status stay;
- `XDG_RUNTIME_DIR` becomes `/run/user/<uid>`.

The machine's user needs `sudo` without a password, which Podman machines
provide; otherwise setup stops with status 1 and says so. Inside those
namespaces setup and the machine's service share one rootless user namespace,
and the service check and the user manager work as on Linux.

The Windows entry forwards its setup marker, the verified sandbox data root,
and the captured host CA choice to the guest. The setup marker selects Windows
command guidance. The pending authentication steps are for PowerShell too:

- a postponed account login is `hull-jade.ps1 login --device-auth`;
- the API method asks to set `$env:OPENAI_API_KEY = '...'` in PowerShell
  before `hull-jade.ps1`. The entry forwards that variable by name.

Basic setup skips the optional login prompt and prints
`hull-jade.ps1 login --device-auth` when authentication is pending;
advanced setup offers the optional device-code login directly inside the
machine. Open its URL in a Windows browser and enter the code. By default the
wrapper saves shared Codex credentials under
`%USERPROFILE%\.config\hull\hull-jade\config`.

`.\hull-jade.ps1 --hull-install` runs the same checks, copies
the checkout's setup inputs and Windows scripts into
`%LOCALAPPDATA%\Programs\hull-jade`, adds that folder to the user
`PATH`, and then runs basic setup from that copy. Later, both
`hull-jade --hull-setup` and
`hull-jade --hull-advanced-setup` run from the installed copy, so
the checkout can be deleted.

Setup then works as on Linux:

- the release, command, guard and qualification reports live in the guest's
  native storage. On Windows the host root is `%USERPROFILE%\.config\hull`
  and the launcher verifies its NTFS ACLs and checks for reparse points before
  admitting state paths on `drvfs`. macOS verifies caller ownership and `0700`
  mode for `~/.config/hull/` over `virtiofs`;
- setup finds the machine's own service at
  `/run/user/<uid>/podman/podman.sock`. Basic setup selects Codex's `provider`
  mode with account authentication; advanced setup offers every mode the
  profile allows (see [Choices and preparation](#choices-and-preparation));
- the Windows launcher asks once about host CA integration before starting the
  machine. On opt-in it enables `--import-native-ca` (Podman 6.0 or later)
  and forwards its choice. The guest uses the imported system bundle. See
  [Trusting a Host CA on Windows](windows.md#trusting-a-host-ca-on-windows);
- the engine uses the `cgroupfs` manager: the memory and CPU budgets are not
  enforced, and the process budget uses the process rlimit, as the launch
  notices state;
- the images are built by the machine's engine.

After a successful setup the entry says to start sessions with
`hull-jade.ps1` from a project directory. A launch looks for the
installation at `~/.local/lib/hull-jade` in the distribution. When
setup installed it elsewhere, set `HULL_JADE_WSL_INSTALLATION` to that
absolute path before running basic setup or launching. When the machine is
recreated, rerun setup to install a new release. The verified host root retains
`hull-jade/config`, `hull-jade/state`, the non-secret
`hull-jade/preferences.json`, mirror profiles and saved toolchain recipes
across recreation on macOS and Windows. Setup uses the portable preferences to
seed defaults and offers to restore missing saved toolchains after activation.
You can also run `hull-jade --hull-toolchain restore` later.

## Readiness and authentication

Setup smoke-checks the actual installed wrapper with the selected state, network
and CA settings, without credentials in its environment or a model request. It
checks the Codex executable; restricted smoke also exercises enforced Unix
socket denial, direct egress denial, own-loopback/pair compatibility and, for
provider mode, the confined proxy deny path. ABI query success alone is not
accepted. Failure prevents activation and returns nonzero.

Completion distinguishes:

| Result | Meaning |
| --- | --- |
| `Sandbox: ready`, authentication pending | Installation/smoke passed; login/key configuration still needs user action. Setup returns zero. |
| `Sandbox: ready`, account login verified | Codex login succeeded through this sandbox; no model request was tested. |
| `Sandbox: ready`, authentication not applicable | Offline sandbox is usable without provider authentication. |
| setup incomplete | A prerequisite/preparation/smoke step failed. Setup returns nonzero and leaves the last activated release selected. |

Account users can reuse shared state or run `codex login --device-auth` in the
selected sandbox (advanced setup offers it interactively; basic setup skips the
login prompt and prints the command below when authentication is pending).
Device-code login must be enabled in the ChatGPT security settings or workspace
permissions. Codex displays the code and verification URL directly and owns
credential persistence; setup never captures codes, credential-bearing URLs or
tokens. Browser sign-in through a callback on `localhost:1455` is unsupported:
no port is published. Login cancellation or failure leaves a ready sandbox with
authentication pending. To log in later:

```bash
"$HOME/.local/bin/hull-jade" login --device-auth
```

API setup does not collect or save an API key. Provider launches with the
`openai-api` or `openai-api-docs` profile forward `OPENAI_API_KEY` by name; the
`openai-account` profile and operator profiles never receive it. Supply that
variable through your normal private secret mechanism when launching.
Unrestricted sessions forward no API key unless
`HULL_JADE_ENV_VARS=OPENAI_API_KEY` lists it.
Setup performs no paid model request. Shell/version smoke, account login and
authenticated model-response evidence remain separate.

The wrapper reclassifies Podman 4.3's successful `Should restart: false` message
as informational (`INFO[...]` or `level=info`), preserving its timestamp and
message. All other stderr bytes, including actual restart-check errors, remain
unchanged; interactive prompts do not wait for a newline. The host-side adapter
is installed by setup and its owned process shares the wrapper shutdown budget.
Legacy direct unrestricted installations lacking host Python or the adapter keep
their original Podman diagnostics instead of gaining a Python prerequisite.

## Verification

Synthetic tests use fake engines, PTYs and disposable native state:

```bash
python3 -m unittest discover -s tests -p test_setup.py -v
bash tests/run-runtime.sh --setup       # container-provided Python/native storage
bash tests/run-runtime.sh --setup-runtime  # opt-in real rootless setup acceptance
bash tests/run-runtime.sh --qualification  # installed-path gate and report checks
```

Runtime checks use existing prepared images, disposable installation/state and
an existing same-host service; they do not enable user services or access real
credentials. Real systemd activation and optional real login require a user to
accept their respective setup prompts. Record unexercised variants as unavailable
in `docs/validation.md` and retain the optional status of a real API-key request.

The `container-setup` requirement coverage is:

| Requirement | Verification |
| --- | --- |
| Basic setup questions and defaults | Basic PTY tests for default budgets, CA opt-in, Codex `provider`/`account`/`HULL_JADE_YOLO`, skipped advanced/login prompts and machine-path prompts |
| Dedicated interactive setup invocation | PTY early-dispatch, mixed-argument/pipeline rejection and help precedence tests for both `--hull-setup` and `--hull-advanced-setup` |
| Workflow questionnaire with explicit defaults | Basic and advanced default/retry/conflict PTY checks; saved-choice rerun; real provider/offline/unrestricted paths |
| Provider setup summary | The setup plan names the effective provider profile. |
| Setup without a launch service offers only unrestricted networking | Basic missing-service stop without fallback; advanced probe order, user-manager unit tests, confirmed/declined/saved-offline questionnaires and failing-`systemctl` PTY run |
| Optional authority requires deliberate selection | Advanced questionnaire without delegation; basic Codex YOLO enablement; separate service confirmation; saved worktree/TTY checks |
| Saved delegation preferences are migrated | Schema 2 preferences with delegation migrated by setup with a notice; managed launches refused until then |
| Installed host prerequisites only | Missing command, unsupported context/platform and strict failed/malformed engine-response tests |
| User-scoped Podman service preparation | Basic verified-endpoint checks; advanced accepted/declined/unavailable systemd and exact-endpoint tests; real existing-service reuse |
| Reviewed setup mutations and maintenance | Basic automatic refresh/apply with failed-refresh rollback; declined advanced plan has no filesystem/image mutation; scoped maintenance/environment tests |
| Protected complete installation | Native manifest copy from Windows checkout, path/ancestor/privacy checks, and refusal of host control or sibling paths as state mounts |
| Portable host wrapper preferences for machine recovery | Desktop CA handoff and recovery PTY test, including unchanged active release and preferences after failed smoke |
| Post-setup saved toolchain restore prompt | Reference fixture checks for accept, decline, failure and no missing toolchains |
| Saved budgets govern managed launches and verification | Managed bootstrap uses and qualifies the effective environment overrides |
| Installation inputs with carriage returns are refused | CRLF manifest input refused before a release exists, with the LF re-checkout command |
| Mode-specific image and guard preparation | Inspection/recipe pin/build failure/guard preflight tests; real compilation and provider/offline/unrestricted smoke |
| Persistent non-secret managed launch preferences | Schema/privacy/secret rejection, empty overrides, argv/stdin/cwd/TTY/status/signal and future-mount tests |
| Credential-preserving authentication assistance | Synthetic direct-terminal login success/failure/cancellation and absent-key cases; real login separately opt-in |
| Verified readiness with separate authentication status | Actual installed guard, proxy deny path, CA off/on, version/shell and explicit pending/not-applicable results |
| Repeatable setup with owned recovery | Lock/publication/interruption/container cleanup tests; real rerun and failed-candidate rollback |

Adversarial regression checks additionally cover managed-command relocation,
retirement failure/rollback, legacy dispatcher upgrade and writable aliases.
Timeout checks include an already-exited group leader and a descendant that
closes pipes on TERM while continuing to run. Tests use a separate Linux
subreaper to collect their own orphaned descendants without leaving zombies.

## Codex's own sandbox in restricted modes

Codex's command sandbox cannot start under the guard (Bubblewrap needs a
Netlink socket that the guard denies; the Landlock-only path refuses to run).
Managed and direct `offline`, `mirror` and `provider` launches therefore add a protected
`-c sandbox_mode="danger-full-access"` before your arguments; the guard,
network mode, read-only image root and capability drop remain the enforced
boundary. A later `--sandbox` or `-c sandbox_mode=...` is your explicit choice
and fails closed if Codex's sandbox cannot start. `unrestricted` sessions keep
Codex's own sandbox.
