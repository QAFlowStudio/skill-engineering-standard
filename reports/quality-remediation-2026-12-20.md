# Quality remediation report — 2026-12-20

## Scope

This report records remediation work following the full repository quality review of the Skill Engineering Standard. Changes are isolated to `feat/standard-v1.0-foundation`; the main branch is not modified.

## Remediations implemented

### L4 evidence and package provenance

- Added a strict per-run `run-manifest.schema.json` and matching template.
- Required exact host/surface/version/model, Skill identity and commit, package SHA-256, scenario-set/scenario/category, execution timestamp, OS, authentication-method category, session/workspace IDs, turn count, exit codes, permission profile and redacted invocation.
- L4 validation now parses each run manifest and cross-checks it against the host and evaluated-Skill evidence.
- Every host record must reference a hashed adapter package manifest.
- The validator checks adapter manifest schema, host surface, Skill identity/version, source `skill-manifest.json` digest, safe/sorted/unique package paths and canonical package inventory digest.
- Evidence and package manifest reads reject symlinked paths and project-root escapes.
- L4 still requires real raw transcripts and independent human review; schema validity is not proof of Agent behavior.

### Packaging and generated Skill correctness

- The host packager now computes a deterministic `package_sha256` from the canonical JSON encoding of the sorted per-file inventory. The adapter manifest itself is excluded to avoid a self-referential digest.
- The package includes an optional root `requirements.txt` for declared runtime dependencies while continuing to exclude development requirements and development-only directories.
- The generator now places boundary runtime code and schema under packaged `scripts/` and `schemas/` paths, and ships the operational reference under `references/`.
- The generated boundary helper declares a pinned runtime dependency; the generated development wrapper delegates to the packaged script.
- Added generated-project and host-package assertions for runtime references, dependency declarations and package inventory digest.

### Markdown resource and path validation

- Skill validation now checks Markdown local links in `SKILL.md` and nested runtime reference documents.
- Added checks for missing links, encoded traversal, Windows drive/UNC paths, single-backslash traversal and symlink references.
- Added regression coverage for nested Markdown references and host packaging.

### Capability-boundary decision provenance

- Proposal source/time are retained separately from decision actor/source/time.
- Status transitions are retained as history events; supersession records an explicit event rather than overwriting the proposal source.
- Register reads/writes reject symlinked parent paths.
- Register and `TASK.md` outputs are staged before replacement; malformed or symlinked task summaries block the update rather than silently drifting.
- Added regression coverage for proposal provenance, supersession, symlink parents, pre-existing staging symlinks and malformed task summaries.

### Asset resolution and dependency audit

- Asset registry, manifest and source-file reads now reject symlink paths and path escapes.
- Python dependency scanning now covers nested requirements includes, cycles, escaping includes, symlinked manifests, `setup.cfg`, PEP 621, Poetry and PDM declarations.
- Added pinned package/version inventory for Poetry, PDM, uv and Pipenv lockfiles, including lockfile hashes and strict-mode failures.
- The scanner remains static: it does not install dependencies, resolve a target OS/Python environment, verify remote artifact authenticity or perform vulnerability scanning. Manual archive review also identified missing ZIP expansion limits in reference parsers and symlink-following risk in a reference report bundler; these are recorded as clean-room implementation controls, not silently treated as cleared.

### CI and documentation

- CI now runs `pip check`, `pip-audit` against the standard repository's declared development dependencies, Python bytecode compilation, schema/example validation, pytest coverage reporting and coverage XML artifact upload. This vulnerability scan does not certify the pinned reference projects.
- The first `pip-audit` run identified `PYSEC-2026-1845` affecting the resolved pytest 8.4.2 development dependency. The development constraint was raised to `pytest>=9.0.3,<10`; the subsequent `pip-audit` run passed with **no known vulnerabilities** in the declared development dependency set.
- A minimum 80% aggregate statement coverage gate is enabled. Checkout, Python setup and artifact upload actions were upgraded to Node 24-compatible major versions.
- Fixed a literal escaped-newline rendering defect and removed duplicate L4/L5 progression prose.
- Aligned software-development-profile wording with the mandatory dual-host L4 requirement.
- Updated the implementation roadmap and contracts to describe the implemented behavior and remaining boundaries.

## Verification snapshot

- Verified GitHub Actions run: [#358](https://github.com/QAFlowStudio/skill-engineering-standard/actions/runs/50580930174).
- Both `validate` and `reference-source-audit` jobs passed; the workflow completed without Node 20 deprecation warnings.
- Test suite: **209 passed**.
- Aggregate statement coverage: **85.21%**, above the enforced 80% minimum.
- Reference audit: 80 Python source files across the three pinned commits; 0 parse errors, 0 supported dependency/lockfile manifest errors, and machine reports archived as CI artifacts.
- This is an engineering verification snapshot, not L3/L4/L5 maturity certification.

## Remaining work — not represented as completed

| Area | Remaining requirement | Current status |
|---|---|---|
| L3 formal acceptance | End-to-end task → boundary → ADR → generation → package → validation across multiple real domains; formal evidence review | In progress |
| L4 Codex | Real CLI discovery, invocation, permissions, multi-turn decision/routing/recovery/regression runs with raw evidence | NOT RUN |
| L4 Claude Code | Same real-host evidence requirements as Codex | NOT RUN |
| Reference project security | Manual review of all static risk-call findings, including archive resource-exhaustion limits, symlink-safe report bundling, path handling, unsafe deserialization, subprocess and network sites | Partial review only |
| Supply-chain assurance | Vulnerability scanning, environment-specific lock resolution, artifact provenance and license/legal review | Not complete |
| L5 | Scheduled evaluations, production monitoring, incident ownership, regression feedback and measurable improvement loop | Not implemented |
| UI acceptance | Actual GitHub desktop/mobile rendered review and host UI behavior | Not verified |

## Acceptance rule

Do not claim L3 until its complete evidence checklist and multi-domain end-to-end scenarios pass. Do not claim L4 until both Codex CLI and Claude Code CLI pass the required real-Agent scenarios with reproducible, hashed evidence and independent review. Do not claim L5 until the continuous production feedback loop is operating and evidenced.
