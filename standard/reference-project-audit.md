# Reference project deep-audit record

## Audit scope and method

This record captures a source-level static audit of the three pinned reference repositories used by the initial nine-asset inventory. It is an engineering/provenance review, not a license opinion or behavioral certification. The inspected refs are immutable commits recorded below. No source code was copied into this standard repository.

| Repository | Audited commit | Rights status | Repository tree |
|---|---|---|---|
| `QAFlowStudio/testcase-design-assistant` | `d35c696c86e68726bad2662a6021fb1ab2213a03` | Custom restrictive license; direct reuse blocked pending explicit authorization | 87 files; recursive tree complete |
| `QAFlowStudio/testcase-executor-assistant` | `4437e77f34eedde3d08d1aa32a55b2ea85d0cf26` | No root LICENSE/LICENCE file in inspected tree; rights unresolved | 53 files; recursive tree complete |
| `QAFlowStudio/doc-edit-assistant` | `093426c9665b9396addaacffa06be842bc0a2b0b` | No root LICENSE/LICENCE file in inspected tree; rights unresolved | 69 files; recursive tree complete |

## Cross-repository findings

1. Public visibility is not a reuse license. All candidate assets remain `reference_only` or `rights_review_required`; none is approved for direct reuse.
2. The testcase-design-assistant license explicitly requires authorization for commercial/internal use and restricts resale, redistribution and paid-product bundling. Its limited GitHub collaboration permission does not grant general redistribution rights.
3. The other two repositories have no root license file in the inspected pinned trees. Treat rights as unresolved; do not infer permission from public access.
4. Standard-library-only implementation does not remove copyright or license obligations.
5. Source tests are not evidence that an extracted asset works independently. Dependency closure, isolation, behavior and host compatibility must be tested on a clean implementation.
6. README patterns are information-architecture observations only. Do not reproduce expressive text, diagrams, images, logos or branding without permission.

## Asset-level audit

| Asset ID | Observed source/dependency facts | Rights disposition | Audit decision / next verification |
|---|---|---|---|
| `workflow.intake-qualification` | `scripts/intake_contract.py` is a ~42 KB Python module importing only `argparse`, `json` and `pathlib` (plus future annotations). A dedicated `scripts/selftest_intake.py` exists in the pinned tree. | Restricted custom license | Direct reuse blocked. Clean-room specification may define generic intake facts, assumptions, gaps, risk and qualification states; independently test source conflicts and critical-gap blocking. |
| `workflow.adaptive-routing` | Candidate references include `references/decision-routing.md`, `references/design-depth.md`, and `scripts/intake_contract.py`; `scripts/selftest_decision.py` exists. The inspected routing logic is documented as standard-library-only. | Restricted custom license | Direct reuse blocked. Independently specify route inputs, deterministic risk gates, confidence/uncertainty handling and minimum-sufficient-depth tests. |
| `artifact.validation-contract` | `validation_contract.py` imports standard-library modules; `case_contract.py` imports `design_validation.py` locally, so the latter is part of its module dependency closure. Dedicated self-tests exist for validation contracts and passing artifacts. | Restricted custom license | Direct reuse blocked. Any clean-room replacement must test schema errors, semantic errors, stale fingerprints, path safety and evidence requirements. |
| `execution.lifecycle-state` | `execution_state.py` imports local `reliability.py` for atomic writes and standard-library JSON/filesystem/time modules. A dedicated `scripts/test_execution_state.py` exists. Repository dev requirements pin `openpyxl==3.1.5`, but this dependency is not imported by the isolated state module. | No root license; unresolved | No source reuse. Clean-room state machine must test legal/illegal transitions, guards, duplicate events, persistence failure and recovery. |
| `execution.evidence-records` | `execution_records.py` is a large (~75 KB) orchestrator importing `html_report.py`, `record_contracts.py`, `privacy_export.py`, `reliability.py`, `execution_state.py` and standard-library modules. The asset is not a single-file component. Tests include `test_execution_records.py` and `test_record_protocol.py`. | No root license; unresolved | No source reuse. Before a clean implementation, define a minimal event/evidence contract and separate storage, privacy projection, HTML rendering and state dependencies. Test tamper detection, redaction, path traversal, missing evidence and append-only semantics. |
| `execution.recovery-policy` | Recovery logic is spread across `scripts/reliability.py` and `scripts/intelligent_decision_layers/recovery.py`; the latter belongs to a local decision-layer package. Tests include reliability and intelligent-decision-layer suites. | No root license; unresolved | No source reuse. Specify bounded retries, idempotency, unknown-side-effect reconciliation, escalation and stop conditions independently. Test retry exhaustion and unsafe replay. |
| `interaction.clarification-ledger` | Candidate is primarily workflow documentation: three-round interaction, information-gap clarification and workflow state transition references. No runtime dependency was identified from the reviewed candidate boundary. | No root license; unresolved | No source reuse. Clean-room contract should distinguish facts, assumptions, unknowns, conflicts, proposals and confirmed decisions; test unanswered critical questions and incremental updates. |
| `host.skill-packaging-adapter` | Four packaging scripts use Python standard-library `argparse`, `pathlib` and `zipfile`. Tests cover host packages and WorkBuddy packaging. These scripts encode host-specific layouts and must not be generalized by copying. | No root license; unresolved | No source reuse. Independently implement adapters against current official host specifications; test archive paths, required metadata, excluded files, deterministic output and install/discovery behavior. |
| `documentation.project-homepage-readme` | Three README files are the reference inputs; no runtime code dependency. The current manifest records all three immutable source commits and states that no source wording/media is copied. | Mixed source rights; unresolved for expressive reuse | Keep only abstract information architecture and claim-discipline observations. Add independent README claims, link, anchor, image, section and rendered-page validation. |

## Dependency and packaging conclusions

- `testcase-design-assistant`: the pinned snapshot contains 36 Python files, with zero parse errors, zero dynamic-import sites and zero supported-manifest errors. No dependency declarations were found in the supported manifest formats. Bare imports from the `scripts/` directory resolve to local modules: `case_contract.py` → `design_validation.py`; `intake_contract.py` → `artifact_passing_contract.py`; `template_adapter.py` → `template_profile.py`. `validation_contract.py` has a larger local closure spanning workbook generation, case/coverage contracts, design validation, proofreading, revision gates/impact, template adapters/profiles and XLSX writing. Its 52 risk-call sites are concentrated in self-test and file/archive workflows and require contextual review; they are not 52 confirmed vulnerabilities. The custom license remains the controlling blocker.
- `testcase-executor-assistant`: the pinned snapshot contains 29 Python files, zero parse errors, one literal dynamic-import site and zero supported-manifest errors. The supported manifest declares `openpyxl==3.1.5` in `requirements-dev.txt`; this does not prove that every candidate module needs it. `execution_state.py` depends on `reliability.py`; `execution_records.py` has a local closure of `html_report.py`, `record_contracts.py`, `privacy_export.py`, `reliability.py` and `execution_state.py`. The recovery layer depends on its local contracts module. Its 10 risk-call sites comprise four archive operations, one atomic file replacement, three file writes and two loopback-only HTTP calls in the behavior-scenario harness. **Review finding:** `bundle_report()` recursively archives files under its output directory and uses `Path.is_file()` without rejecting symlinks or constraining resolved targets. A symlink in a writable report directory could cause an external file to be included in the ZIP. The pinned source tree contains no symlinks, but a clean-room implementation must reject symlink entries and verify every resolved archive input remains under the intended output root.
- `doc-edit-assistant`: the pinned snapshot contains 15 Python files, zero parse errors, zero dynamic-import sites and zero supported-manifest errors. The supported manifests declare `python-docx`, `mistune`, `beautifulsoup4` and `reportlab` for export, plus `pypdf` for tests. These are document-export/test dependencies, not demonstrated requirements for the host packaging scripts. Its 11 risk-call sites comprise eight ZIP operations and three subprocess calls in tests; no dynamic import was found. **Review finding:** all four host packagers collect Markdown files under `references/` and `templates/` with `rglob`, then check only `is_file()`. A symlinked Markdown file can therefore be read and packaged from outside the repository root. The pinned source tree contains no symlinks, but clean-room packagers must reject symlinks and enforce resolved-path containment.
- Host packaging scripts only prove archive construction under their own tests. They do not prove that the generated package installs, activates, loads references or behaves correctly in the target host.


## Additional static security-boundary observations

A targeted static scan was performed on the reviewed candidate modules for shell/process execution, dynamic evaluation, network-client use, recursive deletion, file writes, archive handling and path operations. This is a triage scan, not a complete security audit.

- The reproducible scan found no `eval` or `exec` calls. It did find `subprocess.run` in testcase-design self-test scripts, two `urllib.request.urlopen` calls in the executor's behavior-scenario test harness, and one literal `__import__("os")` call in an executor test. The HTTP test harness binds a local `ThreadingHTTPServer` to `127.0.0.1`; the inspected calls target that loopback fixture, not an external service. These findings are test-harness behavior, not evidence that production Skill execution invokes external commands or network services.
- The executor's `execution_records.py` explicitly describes itself as assessing execution plans and reporting observations, not executing tests. This distinction must remain explicit when reusing its abstract pattern: a record/report generator is not an execution engine.
- The executor state and records modules use filesystem writes, lock-file creation with exclusive-create semantics, temporary files and cleanup. Their clean-room replacements need explicit concurrency, crash-recovery, symlink/path traversal, permissions and partial-write tests.
- The executor records module also creates ZIP archives. Archive creation is not archive extraction, but output paths, included-file boundaries, evidence references and archive contents still require validation.
- The doc-edit host packagers create ZIP files from fixed include lists plus Markdown files under references/templates. The reviewed scripts do not execute shell commands or extract archives. Clean-room adapters should add symlink exclusion, deterministic archive contents, path normalization, duplicate-name and package-size tests.
- The testcase-design candidate validators read JSON and write validation output. Their input/output path handling, malformed JSON behavior, overwrite semantics and path escape behavior must be independently specified and tested.
- No finding here certifies the source code as secure. The static scan only narrows the next dynamic review.

## Promotion decision

**No reference asset is approved for direct source reuse.** The nine candidates may inform independently authored specifications, subject to clean-room provenance and review. Rights status must remain visible in the registry. Promotion requires an independent implementation, dependency lock, tests including negative paths, security review, declared host compatibility and evidence tied to an immutable commit.

## Audit limitations and remaining work

- This is a static audit of the pinned files and repository trees listed above. It is not a full line-by-line security audit, legal opinion, dynamic sandbox run or complete transitive dependency analysis for every repository component.
- No real Codex or Claude Code installation/activation test was performed during this audit.
- No candidate asset has passed independent implementation tests; registry verification must remain `not_run` until those tests exist and execute.
- Re-run this audit when source commits, licenses, dependency manifests or host specifications change.


## Reproducible static dependency inventory

The repository now includes `scripts/audit_python_dependencies.py`, a standard-library-only Python AST scanner. It reads source text and hashes files; it does **not** import or execute files from the reference repositories, install their dependencies, or contact external services.

Before running it, obtain each source snapshot through the approved repository process and verify the exact commit. Do not run setup scripts, tests, package installers or application code from an unreviewed reference checkout.

```bash
git -C ../testcase-design-assistant rev-parse HEAD
python scripts/audit_python_dependencies.py --root ../testcase-design-assistant --repository QAFlowStudio/testcase-design-assistant --commit d35c696c86e68726bad2662a6021fb1ab2213a03 --output audit-results/testcase-design-assistant.json --strict-parse --strict-manifests

git -C ../testcase-executor-assistant rev-parse HEAD
python scripts/audit_python_dependencies.py --root ../testcase-executor-assistant --repository QAFlowStudio/testcase-executor-assistant --commit 4437e77f34eedde3d08d1aa32a55b2ea85d0cf26 --output audit-results/testcase-executor-assistant.json --strict-parse --strict-manifests

git -C ../doc-edit-assistant rev-parse HEAD
python scripts/audit_python_dependencies.py --root ../doc-edit-assistant --repository QAFlowStudio/doc-edit-assistant --commit 093426c9665b9396addaacffa06be842bc0a2b0b --output audit-results/doc-edit-assistant.json --strict-parse --strict-manifests
```

The `rev-parse` output for each checkout must exactly match the pinned commit in this record before its report is accepted. The scanner records per-file SHA-256, Python import edges classified as standard-library/local/third-party-or-unresolved, local dependency closure, declared requirements/pyproject dependencies, dynamic-import sites, and selected security-sensitive call sites. It normalizes common import aliases and skips symlinked Python files. It also records a deterministic Python-source inventory digest and reports unreadable/malformed supported dependency manifests; `--strict-manifests` makes those errors fail the command.

**Risk-call category breakdown (heuristic triage, not vulnerability counts):**

| Repository | Archive handling | File writes | File deletion | Process execution | File replacement | Network access |
|---|---:|---:|---:|---:|---:|---:|
| testcase-design-assistant | 16 | 20 | 6 | 9 | 1 | 0 |
| testcase-executor-assistant | 4 | 3 | 0 | 0 | 1 | 2 |
| doc-edit-assistant | 8 | 0 | 0 | 3 | 0 | 0 |

The testcase-design process-execution findings are in self-test scripts that invoke local migration/validation CLIs; the doc-edit process-execution findings are test subprocesses. The executor's two network calls are loopback requests to its own test server. Archive and file-operation findings still require path, symlink, permissions, overwrite and partial-failure review as described above.

**Manual archive-handling findings from the pinned source review:**

- `testcase-design-assistant`: XLSX template/header parsing in `build_testcase_workbook.py` and `template_adapter.py` reads workbook XML, shared strings and worksheet XML directly from ZIP members. The inspected paths do not enforce per-member uncompressed-size limits, aggregate expansion limits, compression-ratio limits or a maximum member count before reading. The progress gate also calls `ZipFile.testzip()` on an exported workbook, which decompresses members during validation. Because customer templates and generated artifacts can be untrusted, these are resource-exhaustion/ZIP-bomb hardening gaps. The adapter reads a relationship-provided worksheet target without a separate normalized package-URI containment check; it does not extract to the filesystem, so this is not by itself proof of filesystem traversal.
- `doc-edit-assistant`: the Word-template validator opens DOCX archives and reads OOXML parts without explicit archive member-count, expanded-size or compression-ratio limits. This creates a similar resource-exhaustion exposure if the template is not trusted.
- `testcase-executor-assistant`: `bundle_report()` walks the report directory and archives every `is_file()` entry. Since `is_file()` follows symlinks, a symlink inside a writable report directory can cause a file outside that directory to be included in the ZIP. The pinned source tree itself contains no symlinks; this is a reachable path risk, not evidence that an external file was actually disclosed.
- The scanned `subprocess.run` calls in the design/doc-edit repositories are in self-test files and use the local Python CLI harness; no `shell=True` was observed in the inspected call sites. The executor's two `urlopen` calls are in its behavior-scenario test harness and target its loopback test server. The one literal dynamic import is in an executor test file, not the production execution modules.

**Clean-room controls required before adopting archive-related capabilities:** treat all XLSX/DOCX/ZIP inputs as untrusted; cap archive member count, per-member expanded bytes, aggregate expanded bytes and compression ratio; reject encrypted entries, duplicate normalized names, absolute/drive/UNC/parent-traversal paths and symlink entries; validate relationship targets as normalized package-relative paths; use bounded reads and hardened XML parsing; never extract unless required; and ensure output bundlers archive only regular files whose resolved paths remain under the intended root. Add tests for ZIP bombs, malformed XML, duplicate names, symlink entries, traversal names, oversized members and partial failures.

**Interpretation rules:**
- `third_party_or_unresolved` is a conservative bucket; it does not prove the name maps to an installable distribution.
- The scanner resolves both package-qualified imports and unique bare imports from source subdirectories. Ambiguous same-basename local modules are not guessed; they remain unresolved for manual review.
- Machine scan summary for the pinned snapshots: 80 Python files total; testcase-design 36 / testcase-executor 29 / doc-edit 15. All three had zero parse errors and zero supported dependency-manifest errors. Dynamic import sites: 0 / 1 / 0. Risk-call sites: 52 / 10 / 11. Per-file hashes and deterministic source-inventory hashes are stored in the CI artifact. The supported manifest and lockfile inventories report 0 declaration errors and 0 detected lockfiles across these three pinned snapshots.
- A static import edge is not proof of runtime reachability. A local dependency closure is only as complete as statically visible imports.
- Dynamic import sites and risk-sensitive calls require manual review. The scanner is not a vulnerability database, sandbox, license analyzer or security certification.
- A clean scan result does not prove absence of command execution, network access, unsafe deserialization, path traversal or other security issues.
- Only `requirements*.txt` and PEP 621 dependencies in `pyproject.toml` are inventoried. Nested `-r` includes, `setup.cfg`, Poetry/PDM-specific declarations and lockfile resolution are not expanded.
- Declared dependencies are inventoried, not installed, resolved, pinned or vulnerability-scanned.
- Syntax parse errors make the corresponding inventory incomplete; use `--strict-parse --strict-manifests` so they fail the audit command.

**Current execution status:** the scanner has completed against all three exact pinned snapshots in GitHub Actions. The workflow verified each checkout's `HEAD` against the pinned commit before scanning; no source setup, test, package installer or application code was run. The scan produced three JSON reports containing per-file SHA-256 values, dependency edges/closures, dynamic-import and risk-call sites, supported manifest declarations, and deterministic Python-source inventory hashes. Reports are archived as the `reference-project-static-audit` artifact in [workflow run #360](https://github.com/QAFlowStudio/skill-engineering-standard/actions/runs/50581046517). The run completed successfully, including the scanner and the repository test suite (209 tests passed; 85.21% aggregate statement coverage). The scanner now expands nested `-r`/`--requirement` and `-c`/`--constraint` includes with cycle, symlink and repository-containment checks; it also reads `setup.cfg`, PEP 621, Poetry and PDM dependency declarations. It now inventories pinned package/version entries from `poetry.lock`, `pdm.lock`, `uv.lock` and `Pipfile.lock`; it does not reconcile those graphs against a selected Python/OS environment, verify artifact hashes/URLs, install dependencies or perform vulnerability scanning. Those remain separate supply-chain review tasks. The report is static triage, not a vulnerability scan, legal opinion, dynamic sandbox run or security certification.
