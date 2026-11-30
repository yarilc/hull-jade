# Design

## Context

See proposal.md for the motivation and the dry run's plan.

**What the tag contains.** `sandbox-ref-37` (`be37568`) holds three functional reference changes:
- `add-read-only-dependency-mirror`;
- `fix-mirror-build-context-and-windows-profiles`;
- `fix-mirror-python39-verify-and-wrapper-test`.

The dry run also lists four other changes:
- `declare-engine-image-capabilities`: Codex's `session-container-engine` already has "Engine image declares its capabilities", from the `ref-36` adoption;
- `speed-up-wrapper-adoptions`, `close-changes-in-working-session` and `add-mirror-delta-validation-scripts`: they are reference-only (`adoption-runner`, `reference-propagation`, `change-validation` and `mirror-validation`). The wrappers carry the rule of `change-validation` in `AGENTS.md`, which Codex already has.

**Reference evidence.** `sandbox-container/docs/validation.md` records `tools/mirror-validate` at `be37568`:
- native Rocky Linux 9 (Python 3.9.25, Podman 5.8.0): 22 passed, 0 failed, 0 skipped, with `tools/shellcheck.sh` and `tools/powershell.sh` passing;
- WSL: 21 passed, 0 failed, 1 skipped;
- Windows Podman machine on PowerShell 7.7: 23 passed, 0 failed, 1 skipped.

The reference's own runner modes and full unit discovery at `sandbox-ref-37` are still listed as pending there.

**Claude's adoption.** Claude is adopting the same tag in `claude-container` (`adopt-sandbox-ref-37`, not yet closed). Its plan found the same five integration points that Codex's `review:` lines show. Codex's own files differ from Claude's in names and in some test code, so this change reads Codex's files and does not copy Claude's edits.

**Codex's review lines.** Of the 63 lines, most only mention a shared file. Those that matter:

| Line | Finding |
| --- | --- |
| `Containerfile:61`, `.containerignore:7-8` | `network/revisions.py` is missing; `network/mux.py` imports it (`from revisions import MUX_PROTOCOL`), and so does `relay.py` |
| `tests/test_image_pins.py:148-152` | the relay-input checks name only `relay.py` and `mux.py` |
| `tests/test_runtime.py:343,354` | the build-context allowlist case lists only the two files |
| `tests/test_network_runtime.py:84-94` | the fixture installation copies `network/*.py`, which now includes the mirror modules, but neither `setup/mirrors.py` nor `setup/mirror-catalog/` |
| `tests/test_network_runtime.py:846` | the protocol case replaces ` mux=1`, which no longer occurs at `MUX_PROTOCOL = 2` |
| `tests/test_setup_runtime.py:139,148` | it expects `abi3-seccomp-mux-v1`; the mutation pattern `"' mux=1 tls=' + ENFORCEMENT"` no longer occurs in `network/proxy.py` |
| `tests/test_setup_wrapper.py:96-113,287` | `answers()` asks for authentication in every non-offline mode; the invalid-mode message lacks `mirror` |
| `tests/run-runtime.sh:20-23` | the fixed `--shared` list lacks the two new shared test modules |
| `AGENTS.md:39-50`, `README.md:209,217-218`, `docs/network-contract.md:40` | hand-written lists of shared tests and relay inputs |

The other review lines, in comments and documentation paths, only name a file and need nothing.

## Goals / Non-Goals

**Goals:**
- Shared files byte-identical to `sandbox-ref-37`, with the manifest on `be37568`.
- Codex's provider default, OpenAI profiles, `CODEX_YOLO` and pins unchanged.
- Every Codex-owned list that names shared files or modes is complete for the tag, and each is checked by a test where one exists.
- Closure in the working session, with every other run as follow-up.

**Non-Goals:**
- No edit to a shared file. A defect there pauses the change for a reference fix under a new tag.
- No reference-only file (`tools/*`, `tests/test_mirror_validate.py`) and no reference-only capability.
- No change to the image pins, the base image or the engine image.

## Decisions

### D1. Apply with `tools/propagate.py`, keeping the planning directory off `main`

The tool refuses a target whose tree is not clean, and this change directory is untracked. During apply:
1. `git stash push -u -- openspec/changes/adopt-sandbox-ref-37`;
2. the dry run, then `--apply`, from `sandbox-container`;
3. `git stash pop` on `adopt-sandbox-ref-37`.

*Alternative:* commit the planning directory on `main` first, as the `ref-36` adoption did. That leaves an unapplied planning commit on `main` if the adoption pauses.

### D2. The build context names `network/revisions.py`, and a test keeps it complete

- The `Containerfile` copies `network/revisions.py` beside `relay.py` and `mux.py`, and `.containerignore` admits it.
- `tests/test_image_pins.py` updates its relay-input checks, and takes the reference's `BuildContextTests` with the helper it needs. That test checks every shipped build context (`.`, `network`, `launcher/engine`) against its allowlist and the local imports of the copied modules, so the next missing input fails as a unit test, not at image build.
- `tests/test_runtime.py` updates its build-context allowlist case.

### D3. Codex's runtime and setup tests follow protocol v2 and `mirror`

- **`test_network_runtime.py`:**
  - `setUp()` copies `setup/mirrors.py` and `setup/mirror-catalog/`, so the fixture installation matches a release;
  - the protocol case replaces ` mux=2` with ` mux=1`.
- **`test_setup_runtime.py`:**
  - it expects `abi3-seccomp-mux-v2`;
  - the historical-proxy mutation removes ` tls={ENFORCEMENT}` from the readiness line of `network/proxy.py`, and asserts that the source changed, so the negative case cannot silently turn into a no-op again;
  - `answers()` asks for authentication only in `provider` and `unrestricted`, as setup does, and adds the `mirror` acknowledgement and the egress runtime directory.
- **`test_setup_wrapper.py`:**
  - `answers()` follows the same questionnaire;
  - the saved-modes case adds a saved `mirror` mode. An empty override over saved `mirror` selects Codex's provider default and needs setup, like saved `offline`. No override, or `unrestricted`, reaches the first engine query;
  - the invalid-mode message reads `must be offline, mirror, provider, or unrestricted`.
- **`tests/run-runtime.sh`:** the `--shared` list gains `test_dependency_mirror` and `test_mirror_profiles`. It must equal the shared `tests/test_*.py` modules of `SHARED_TESTS` in `tests/test_alignment.py`, except `test_setup` (which `--setup` runs), as the `ref-36` adoption checked.

### D4. Spec deltas: the reference's changes mapped onto Codex's requirements

- **`dependency-mirror`:** the reference's spec unchanged, since it names no wrapper.
- **Requirements that equal the reference's `ref-36` text apart from names:** they take the `ref-37` text. These are `session-container-engine`'s network boundary, the two `windows-launcher` requirements, "Provider residual exfiltration acknowledgement" and "Setup without a launch service…". In the Windows scenario, "a reference setup" becomes "a setup".
- **Codex's condensed requirements** (`network-egress`, the other four of `container-setup`): each takes the reference's added sentence, scenario or `mirror` mode on its own text.
- **Mode admission:** the reference's "Offline is the default runtime mode" (`container-launcher`) and "Runtime modes with an offline default" (`network-egress`) map to Codex's "Operator-selected runtime modes", with the `provider` default kept.
- **Not applicable:** "Profiles without authentication methods", because Codex declares methods.
- **Added beyond the reference:** `container-session` "First-user setup guidance" lists `mirror`, as the shared help does for provider-default profiles.
- **Description length:** two descriptions would have passed 500 characters through this change. The mirror offer moves into the "First setup choices" scenario, and "mirror mode refuses CONNECT" into its own scenario.

  A scratch archive run on 2026-11-30 merged `+14, ~22, -0`. All 13 specs validated, and the strict warnings stayed 23, as on `main`.

### D5. Documentation from the reference's text, with Codex's names

`README.md`, `docs/setup.md` and `docs/network-contract.md` take the reference's mirror sections:
- mode tables and the `mirror` mode;
- `--container-mirror`, the catalog and profile files, Windows drive paths;
- `.sandbox-mirrors.json` and the DNF, Maven, PyPI, npm, Cargo and Go settings;
- the request-visibility notice;
- the dependency mirror contract.

They keep Codex's provider default and OpenAI text. The hand-written lists become complete:
- the relay inputs in `README.md` and the network contract;
- the shared tests and the mirror modules in `AGENTS.md`;
- the mode lists in `AGENTS.md`'s commands and restricted-mode paragraph.

The parity table updates Codex's row and copies the reference row. Copying Codex's row into the other repositories happens after the merge, because Claude's checkout is in the middle of its own adoption.

### D6. Checks in the working session

The session has a private engine with the toolchain library images only. It has no Codex runtime or guard image, no network, `noexec` `/tmp`, and a drvfs checkout.

**Runs here:**
- the manifest and alignment tests on the host Python;
- the unit suites in disposable `localhost/docgen:1.0.0` (Python 3.12) and Rocky Linux 9 (`c7307cfbcff9`, Python 3.9) containers, with private executable `tmpfs` storage, as in Pi's `ref-36` record;
- `bash -n`, `py_compile`, `git diff --check`, `openspec validate --strict` and the scratch archive run.

**Unavailable here, so follow-up after closure:**
- the runner modes;
- `tools/shellcheck.sh` and `tools/powershell.sh`;
- `tools/adoption-run.sh`;
- `tools/mirror-validate.{sh,ps1}`;
- `tools/windows-validate.ps1`.

## Risks / Trade-offs

- [Installations need new images: `MUX_PROTOCOL` 2, guard revision `abi3-seccomp-mux-v2`, a new runtime input] → stale artifacts fail closed before the session. The README and `docs/setup.md` say to rerun `--container-setup` with image refresh.
- [No real-engine run of Codex before closure, and the reference's own ref-37 runner modes are still pending] → the shared files are byte-identical, and the mirror itself passed `mirror-validate` on three hosts. Every Codex edit is covered by a unit, static or scratch check here. `adoption-run.sh` and `mirror-validate` against Codex lead the follow-up.
- [Claude's adoption is open in parallel] → this change touches only `codex-container`. Parity rows reach the other repositories after both adoptions merge.
- [`answers()` covers a `mirror` path that no Codex runtime case runs yet] → it is kept in step with setup, so a later mirror case does not fail on the questionnaire.
