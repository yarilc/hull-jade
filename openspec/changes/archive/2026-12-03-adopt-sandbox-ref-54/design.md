# Design

## Context

See proposal.md for the motivation. Claude's archived `2026-12-03-adopt-sandbox-ref-54` is the pilot this change follows. This section records where Codex differs.

**The plan** (`python3 -I ../sandbox-container/tools/propagate.py <clean clone> sandbox-ref-38 sandbox-ref-54`, dry run). The tool refuses a tree with uncommitted changes even for a dry run, so it ran on a clean clone of `main` once this change directory existed.
- 36 modified, 3 added and 12 removed shared files; no "not adopted" file.
- Current-state references: `AGENTS.md` (1), `docs/setup.md` (2), `docs/network-contract.md` (4 moved, 13 kept).
- Rendered docs: `README.md` and six guides.
- 17 review lines; 18 reference changes.
- Checklist:
  - unit `tests.test_reference_copy tests.test_alignment tests.test_agent_profile`;
  - then `--setup-runtime`, `--qualification`, `--wrapper`, the default mode and `--network`, all in full, because `network/agent_profile.py` changed in the range.
- `Prepare in the session:` the engine image.
- `Images needed:` `localhost/codex-cli:latest` and `localhost/codex-guard-toolchain:development`.
- Two `migration:` lines: `--shared` is still offered, and `--wrapper` still runs `test_launcher.py`.

**The current files:**
- **Documentation:**
  - `README.md` has 1556 lines. A render with Codex's profile against the `sandbox-ref-54` templates gives a 117-line `README.md` plus six guides. The rendered `README.md` already shows provider as the setup default, the two sign-in methods with their hosts (`codex-container login --device-auth`), and the residual exfiltration limit.
  - The rendered set has no text on:
    - Codex's own sandbox under the guard;
    - the `openai-api-docs` profile and the documentation MCP host;
    - enabling device-code sign-in in ChatGPT;
    - the `CODEX_YOLO` accepted values and `--yolo`;
    - the isolated home's separate sign-in;
    - offline sessions not reaching the OpenAI API;
    - telling Codex about toolchains;
    - the pinned-input update procedure.
  - Generic details of the old `README.md` that the templates leave out include the `chmod 700` migration, per-mount maxima, name collisions, the verification record format, and the build context's relay exceptions and unfiltered `RUN` steps.
  - The `Containerfile` comment points to the README section "Updating pinned image inputs".
  - `docs/setup.md` links the README's "Toolchains" and "Trusting a host CA on Windows" sections.
  - `agent/readme-notes.md` does not exist.
- **The entry:** `codex-container.sh` equals the reference's `sandbox-ref-38` entry under Codex's name. The `sandbox-ref-54` entry adds the six-line Darwin dispatch.
- **The runner:** `tests/run-runtime.sh` has a `--shared` mode with a 19-module list, and `--wrapper` runs `test_[lw][ar][au]*.py`.
- **The network suite:** `tests/test_network_runtime.py` has 27 cases.
  - `docs/launcher-test-map.md` assigns 18 to the reference's coverage and keeps 8 for Codex:
    - `test_actual_codex_shell_tool_with_synthetic_responses_api`;
    - `test_cli_permission_modes_api_key_and_optional_controls_both_state_modes`;
    - `test_codex_native_sandbox_fails_closed_under_the_guard`;
    - `test_documentation_mcp_host_only_with_account_and_api_docs`;
    - `test_real_documentation_mcp_through_the_production_proxy` (opt-in, real host);
    - `test_guarded_arguments_stdin_status_and_tty_both_state_modes`;
    - `test_leftover_delegation_opt_in_and_other_values`;
    - `test_tls_destination_binding_controlled_profiles`.
  - No Codex case is obsolete.
  - The shared `tests/test_guard.py` builds its harness as `NetworkRuntime('test_provider_uses_real_proxy_and_cleans_resources')`.
  - The installation copies a hand-written list plus `setup/toolchain-catalog` and `setup/mirror-catalog`, which this adoption removes.

**The specs.**
- Codex's layout differs from the reference's:
  - the reference's `container-launcher` requirements live in Codex's `container-session`, often under other names;
  - Codex has no "Standard runtime security policy" or "Evidence-based isolation documentation";
  - Codex has its own documentation requirements, for persistent state, temporary storage, session behavior, verification inputs, the build context and worktrees.
- Compared by name, across all of Codex's capabilities, after mapping the profile names, against the reference at `sandbox-ref-38` and `sandbox-ref-54`:
  - 9 modified requirements and the removed one still equal the reference's `sandbox-ref-38` text;
  - 8 differ in Codex's own wording, "Hardening controls are documented" among them, which Codex keeps in `container-isolation`;
  - 22 are new, 7 of them for `macos-launcher`;
  - 4 modified reference requirements have no Codex requirement of the same name. "First-user setup and migration guidance" and "Document parent-directory usage and access scope" correspond to Codex's "First-user setup guidance" and "Document mount scope and limitations".

**The session:**
- Podman engine with the `cgroupfs` cgroup manager, network open.
- No Codex image is prepared. The guard toolchain inputs match the cached `localhost/sandbox-container-guard-toolchain:development` (`41079716986b`).
- The session cannot nest a rootless engine (`newuidmap` fails), as recorded in the `sandbox-ref-54` record of `sandbox-container` and in Claude's adoption.

## Goals / Non-Goals

**Goals:**
- Codex's shared files, manifest and entry match `sandbox-ref-54`.
- Every Codex-specific fact of the old `README.md` lives in the rendered set or in `agent/readme-notes.md`.
- Every Codex requirement names the file that holds the fact it requires.
- Codex's runner and suites follow the narrow perimeter.
- The checklist's runtime modes run in this session with Codex's images.

**Non-Goals:**
- Copying Codex's parity row into the reference and the other wrappers: done once after the five adoptions.
- The engine image and its cases, which this session cannot run.
- Changes to Codex's image inputs, profile or policies. The `Containerfile` stays byte-identical, comment included.
- Generic details that the reference's templates dropped. Codex aligns with the reference rather than keeping them in its notes (operator's decision during proposal).

## Decisions

### D1. Order of the steps

1. Stash this change directory, run `--apply`, and restore the directory. The tool also renders the docs, without notes at that point.
2. Copy the `sandbox-ref-54` entry under Codex's name.
3. Write `agent/readme-notes.md`, then re-render with `python3 -I ../sandbox-container/tools/render_docs.py --target . --tag sandbox-ref-54`. `--check` holds the result.
4. Apply the migration, the review lines, the guidelines and the links to removed README sections.
5. Build the images, run the checklist, record.

### D2. What moves to `agent/readme-notes.md`

Codex-specific facts that the rendered set does not state:
- **Running Codex:** argument forwarding to `codex`, shell mode, the alias.
- **Provider profiles:**
  - `openai-api-docs` with its hosts, and when `OPENAI_API_KEY` is forwarded;
  - the documentation MCP host;
  - enabling device-code sign-in;
  - the residual-exfiltration hosts of `openai-api-docs`;
  - offline sessions not reaching the OpenAI API.
- **Codex's own sandbox:** why restricted launches add `--no-daemon -c sandbox_mode="danger-full-access"`, and how unrestricted sessions keep it.
- **Approval bypass:** `CODEX_YOLO` and `--yolo`, the accepted values in any case, and their limits.
- **The isolated home:** its separate configuration, sessions and sign-in; nothing is copied between the two.
- **Toolchains and Codex:** the `AGENTS.md` line and the protected `CODEX_` and `OPENAI_` variables.
- **Updating pinned image inputs:** the four-step procedure, under that exact heading, so the `Containerfile` comment stays true without changing an image input.

Before deleting the old text, each `##` and `###` section of the old `README.md` is mapped to where its content now lives:
- the rendered `README.md` and guides;
- `docs/setup.md` and `docs/network-contract.md`;
- the notes;
- or "dropped with the reference's templates", for generic details only.

A Codex-specific fact without a home goes to the notes. The map goes into the validation record as a table.

### D3. Specs

**Reference requirements** changed since `sandbox-ref-38`:
- **Same name:** each takes the reference's `sandbox-ref-54` text with Codex's names:
  - `codex-container`, `CODEX_CONTAINER_*`, `CODEX_HOME`, `/codex-home`;
  - `localhost/codex-cli`, `codex-egress`, `codex-guard-toolchain`, `io.codex-container`.
- **Codex's own wording:** the change goes in by hand.
  - **Mode-specific preparation:** only "mirror catalog" becomes "mirror modules"; the reference's other edit shortens the same text.
  - **The staged CA bundle:** keeps `/codex-home/ca/bundle.pem` and the isolated-home sentence.
  - **The three platform requirements:** gain Apple Silicon. Codex's wording stays, "agent code" included in the new scenario.
  - **The toolchain command:** keeps "agent session".
- **Other capabilities:**
  - the released-name retry and the leftover delegation refusal go to `container-session`;
  - the hardening documentation stays in Codex's `container-isolation`.
- **Codex counterparts under other names:**
  - "First-user setup and migration guidance" (reference-only text) corresponds to Codex's "First-user setup guidance";
  - "Document parent-directory usage and access scope" corresponds to Codex's "Document mount scope and limitations".

  Both are rewritten with Codex's documentation requirements below.
- **Not ported:**
  - "Standard runtime security policy" and "Evidence-based isolation documentation" have no Codex counterpart. "Launch inputs on SELinux hosts" carries the SELinux behavior.
  - Codex's "Resource budgets are verified, not assumed" stays unchanged: the reference's edit touches a scenario Codex does not have.
- **New and removed:**
  - The new `macos-launcher` capability takes the reference's purpose and seven requirements, with "from the codex-container checkout".
  - "Release catalog of reviewed recipes" is removed with the reference's reason and migration.

**Codex's own documentation requirements** name the rendered file that holds each fact (the operator's choice): `docs/security.md`, `docs/linux.md`, `docs/toolchains.md`, the `README.md` Quick Start, or the Codex notes. They drop the generic details the templates left out.

OpenSpec refuses a MODIFIED block that drops a scenario, so each keeps its scenario titles, with new content:
- "Existing user migrates" covers the private isolated home and the return to shared state.
- "User discovers interrupted creation limits" cites the help's 20-second shutdown bound.

"Case-insensitive YOLO environment values" and "Residual exfiltration disclosure" keep "README": the notes carry the accepted values and the `openai-api-docs` hosts.

**One inherited warning:** "Launch inputs on SELinux hosts" (607 characters) warns under `--strict`, as in the reference and Claude.

### D4. The narrow perimeter

- **`tests/run-runtime.sh`:**
  - `--wrapper` runs `test_wrapper.py`;
  - the `--shared` mode, its module list and the empty-pattern branch go;
  - the engine socket is found as in the reference's and Claude's runners. Inside a session, `CONTAINER_HOST=tcp://127.0.0.1:2375` names the session container engine, whose Unix socket the test containers bind; elsewhere the reported socket loses its `unix://` prefix. Codex's runner only accepted a Unix `CONTAINER_HOST` or the runtime directory's socket, and a bare path, so no runtime mode could start in this session. This was added during apply, on the operator's decision.
- **`tests/test_network_runtime.py`:**
  - keeps the 8 cases the map keeps for Codex, and `test_provider_uses_real_proxy_and_cleans_resources`, with every helper they or `tests/test_guard.py` use;
  - removes the other 18 cases and the helpers only they used;
  - installs every path of `qualification_records.SHARED_CODE`, with the guard files it builds itself, instead of the hand-written list and the catalog copies;
  - gives the workspace a random suffix.
- **`tests/test_wrapper.py`:** since `sandbox-ref-54` (reference commit `c2166f4`), the offline `--container-qualify-probe` runs only in the gate's canonical scratch tree beside the installation. `test_qualification_probe_receives_no_codex_arguments` builds that tree as the reference's `test_qualification_probe_mounts_its_scratch_state_without_label_checks` does. Before the fix it failed with `invalid offline qualification scratch paths`, a failure the adoption caused. OpenCode, Pi and Antigravity carry the same case.
- **`tests/test_runtime.py`:**
  - `test_containerized_caller_with_remapped_socket` strips a `unix://` prefix from the reported socket. The session engine (Podman 6.2.0) reports a URL, and the case failed deterministically on it, independently of the adoption. Added during apply, on the operator's decision; OpenCode carries the same case;
  - random workspace suffixes in each class that starts sessions;
  - the session-engine listing on the run's prefix;
  - `TMPDIR` on the native volume in `RuntimeTests`.
- **`AGENTS.md`:**
  - "Project Structure": the macOS entry paragraph, the rendered docs with `agent/readme-notes.md`, no `mirror-catalog/`, and the Windows pointer to `docs/windows.md`;
  - "Shared and agent-specific files": `test_macos_launcher.py` in the list;
  - "Testing Guidelines": opens with the adoption checklist and Codex's own modules instead of `--shared` and the shared launcher tests;
  - "Security & Configuration": the image update procedure in the README's Codex notes.
- **`docs/setup.md`:** points to `docs/toolchains.md` and to the Windows CA section of `docs/windows.md`.

### D5. Images

- **The guard toolchain:** built from the shared `network/guard-build.Containerfile` as `localhost/codex-guard-toolchain:development`, as `network/README.md` documents. With identical inputs the engine's cache gives the reference's layers.
- **The runtime image:**
  - Built with `CODEX_CONTAINER_NETWORK=unrestricted CODEX_CONTAINER_MAINTENANCE=1 ./codex-container.sh --container-build` from the pinned `Containerfile` (Codex 0.169.0).
  - The launcher refuses the session's TCP engine, so the build runs from a runner container that mounts the engine's Unix socket, as Claude's did.
- **The engine image:** not built. The session cannot run nested engines, and its presence would turn offline sessions into engine qualifications that fail here.

### D6. Verification in the session

- **Static checks:**
  - `git diff --check`;
  - `bash -n` on the entry and the agent part;
  - `bash ../sandbox-container/tools/shellcheck.sh .`;
  - the render check;
  - the Python 3.9 compile of the changed tests.
- **Unit checks:**
  - the checklist's unit entry on the host;
  - Codex's unit discovery in Docgen;
  - `tests.test_reference_copy` proves the byte identity.
- **Runtime modes:** two waves on Haiku subagents. First `--qualification`, `--network` and the default mode; then `--wrapper` and `--setup-runtime`. Load failures are rerun alone.
- **Expected unavailable checks:**
  - the offline `--setup-runtime` case and the engine-image cases (no nested engine);
  - `tools/powershell.sh` (pinned image not prepared);
  - the budget cases on `cgroupfs`;
  - `test_real_documentation_mcp_through_the_production_proxy` unless its opt-in is set.

### D7. Parity

The tool moves the "Contract adoption" cells of Codex's row and of the reference row. Codex's "Real enforcement" cell gains this adoption's results. The copy of Codex's row into the other repositories waits until the five adoptions are merged.

## Risks / Trade-offs

- **[A Codex-specific fact is lost with the old `README.md`]** → The section map in the record shows where each old section's content lives (D2). The old file stays in Git history.
- **[Users lose generic details the old `README.md` gave]** → This is the operator's decision. The behavior stays specified in Codex's requirements, and the reference's guides are the shared documentation.
- **[A hand-merged requirement drops Codex's wording or the reference's change]** → Each merge is reviewed against both inputs, and the change validates with `--strict`.
- **[Trimming `test_network_runtime.py` breaks `test_guard` or the kept cases]** → Unit discovery imports it in Docgen, and `--network` runs the nine kept cases.
- **[The image build fails on network or pins]** → The runtime modes are recorded as unavailable with the reason, and move to the release's `adoption-run.sh`.

## Migration Plan

Rollback is a revert of the adoption merge. Codex's installations refresh with `--container-setup` after the merge. The operator pushes.
