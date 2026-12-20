# Reference-project dependency audit scenarios v1

## Purpose

Verify that the reference-project inventory is reproducible and useful for dependency/security triage without executing untrusted source code. These scenarios validate the audit tool, not the security of the source repositories.

## Preconditions

- Use only the three immutable source commits listed in [the audit record](../../standard/reference-project-audit.md).
- Verify each local checkout's `git rev-parse HEAD` exactly matches the recorded commit.
- Run the scanner from this standard repository. Do not run source-project setup scripts, tests, package managers or application code.
- Preserve generated JSON reports and review any changed file hashes before updating the audit record.

## Scenarios

| ID | Scenario | Expected observable result | Failure condition |
|---|---|---|---|
| RPA-001 | Scan a pinned source checkout | Report records exact repository and commit; each Python file has a SHA-256 digest | Wrong source identity or missing digest |
| RPA-002 | Classify imports | Standard-library, local and third-party-or-unresolved imports are distinguished | Third-party imports silently treated as standard library |
| RPA-003 | Resolve local dependency closure | Relative and absolute local imports produce a deterministic transitive closure | Local dependency omitted without a limitation or unresolved marker |
| RPA-004 | Detect aliases and dynamic imports | Common import aliases are normalized; dynamic imports are recorded with line and literal module when available | Aliased dynamic import or command call is silently ignored |
| RPA-005 | Triage security-sensitive calls | Selected process, shell, network, file mutation, archive and deserialization calls are reported with source locations | Tool claims a clean scan is a security certification |
| RPA-006 | Inventory declared dependencies | requirements files and pyproject runtime/optional dependencies are recorded with their source declarations | Declared dependency is reported as installed or vulnerability-free |
| RPA-007 | Handle malformed source | Syntax errors are recorded; `--strict-parse` returns non-zero | Parse error silently disappears |\n| RPA-011 | Handle malformed dependency manifests | Supported manifest read/parse errors are included in the report; `--strict-manifests` returns non-zero | A malformed `pyproject.toml` or unreadable requirements file is silently treated as no dependencies |\n| RPA-012 | Bind report to exact Python source inventory | Deterministic `python_source_inventory_sha256` changes when any inventoried Python file changes | Two different Python source inventories produce the same report identity without an explainable collision |
| RPA-008 | Reject symlinked source files from scan | Symlinked Python paths are listed as skipped and target bytes are not scanned | Scanner follows a source symlink |
| RPA-009 | Preserve source safety | Scanner reads text and hashes files without importing/executing source or installing packages | Any source code execution or package installation |
| RPA-010 | Reconcile report with audit narrative | Human reviewer updates per-asset dependency findings only when supported by pinned report and manual review | Scanner output is treated as a legal opinion or complete dynamic/security audit |
| RPA-011 | Handle malformed dependency manifests | Supported manifest read/parse errors are included in the report; `--strict-manifests` returns non-zero | A malformed `pyproject.toml` or unreadable requirements file is silently treated as no dependencies |
| RPA-012 | Bind report to exact Python source inventory | Deterministic `python_source_inventory_sha256` changes when any inventoried Python file changes | Two different Python source inventories produce the same report identity without an explainable collision |

## Fixture tests

The deterministic test suite covers stdlib/local/third-party classification, relative import closure, aliased dynamic imports and process calls, per-file SHA-256 and deterministic source-inventory digest, parse and dependency-manifest error reporting, requirements/PEP 621 inventory, non-execution, and symlink exclusion.

Run:

```bash
python -m pytest -q tests/test_python_dependency_audit.py
```

## Evidence status

- Scanner implementation and fixture tests: automated CI evidence required after commit.
- Pinned repository snapshot scans: **NOT RUN** until the exact source checkouts are available and commit identities are verified.
- Runtime dependency validation, dynamic behavior, vulnerability analysis, license/legal review and full security assessment: **NOT RUN** by this scenario set.
- Passing fixture tests proves only the scanner's tested static behavior. It does not upgrade any reference asset's rights or approval status.
