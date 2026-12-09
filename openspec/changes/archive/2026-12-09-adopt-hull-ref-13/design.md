# Design

## Context

The reviewed plan is `.release-ref13-logs/tag-hull-jade.log` from
`hull-core` tag `hull-ref-13` (`48971b7ecd5998328dcd66708fbf36cf75eba4d7`).
The reference's archived changes `add-project-egress-acls`,
`align-openspec-toolchain-docs`, `expand-hull-help`,
`move-openspec-to-toolchain`, `prepare-hull-ref-13`,
`trim-wrapper-readme-notes`, `use-notmpcopyup-for-ephemeral-home` and
`use-powershell-toolchain-and-fix-pssa` define the deltas. The checklist map is
`tools/test-areas.json` sha256
`1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4`.

No spike was needed: every wrapper-owned decision follows the reference
changes and the reviewed plan.

## Goals / Non-Goals

**Goals:** adopt the tagged shared code unchanged, migrate the two wrapper-owned
areas in the same change, keep the wrapper's main specs in sync through the
archive, and record every check that the working session can run.

**Non-Goals:** changing the runner, editing shared files here, adding a wrapper
mode, modifying `hull-core` or another wrapper, claiming capabilities the
wrapper's specs do not declare, and running real provider traffic.

## Decisions

- **D1 — Apply the reviewed plan first.** `tools/propagate.py --apply` creates
  `adopt-hull-ref-13` and writes the shared files, the manifest, the tag
  references and rendered documents. Wrapper-owned edits follow on that branch;
  the dry-run review lines are checked against hand-written lists rather than
  edited mechanically.
- **D2 — OpenSpec packaging.** `OPENSPEC_VERSION` and the openspec npm install
  are removed. The `NODE_EXTRA_CA_CERTS` export stays: in this wrapper it is
  also used by the remaining pinned `@openai/codex` npm install, so removing it
  would drop opt-in host CA trust from that step. Codex-specific docs and the
  rendered README notes now point at the toolchain library. `tests/image-smoke.sh`
  does not exist in this wrapper; the assertions go into `test_image_pins.py`
  and `test_runtime.py`, which are the wrapper's credential-free image checks.
- **D3 — Static help.** `agent_help()` prints four fixed ASCII lines. They move
  verbatim to `agent/help.txt`; `tools/render_docs.py --target . --tag
  hull-ref-13` then inserts them into `help/*.txt`. The alignment test treats a
  remaining hook as a defect, so no compatibility shim is kept.
- **D4 — Delta scope.** Only the capabilities already present in this wrapper's
  `openspec/specs/` receive deltas. The reference's `toolchain-state`,
  `project-egress-acl`, `egress-traffic-log` and `wrapper-help` are not invented
  here. Schema 3 and `check` are recorded under `toolchain-library`; static
  agent help and bounded hooks under `shared-launcher`; the image change under
  `runtime-image` and `container-isolation`.
- **D5 — Wrapper-specific wording.** Reference requirements that name
  `HULL_CORE_*` are rewritten to `HULL_JADE_*`; the reference's "shell
  containers" become "Codex and shell containers". Existing scenarios are kept
  when a MODIFIED block replaces a requirement, so no prior guarantee is lost.
- **D6 — Runner modes are unavailable here.** The wrapper images
  `localhost/hull-jade:latest` and `localhost/hull-jade-guard-toolchain:development`
  are absent and `podman` cannot pull from `localhost` in this session. The
  modes are recorded with that exact reason and moved to the follow-up; they
  are not treated as change-caused failures.
- **D7 — Verification before closure.** The host checklist, legacy-name check,
  render check, `git diff --check`, `bash -n`, strict change and main-spec
  validation, image pins, agent-profile and wrapper/setup suites run in the
  session. Shared fixture-only tests rely on the tagged manifest and the
  reference's record, as the propagation workflow prescribes.

## Risks / Trade-offs

- Images cannot be rebuilt here, so the image's `openspec` absence is proven by
  static recipe and script assertions and must be rechecked with a real build
  after closure.
- `openspec archive` merges MODIFIED blocks into main specs; the delta text is
  checked against the current requirement names before archiving.
- The parity table's history cells stay as recorded; only the current reference
  line and the Codex/referee adoption cells move to `hull-ref-13`.
