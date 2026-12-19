# Reusable engineering assets

This catalog contains reviewed, versioned building blocks for generated Skills. It is not a dumping ground for copied source files.

## Current registry

- [Machine-readable asset registry](registry.json): inventory of eleven patterns: nine reference-only or rights-review candidates plus two independently implemented cross-domain PoCs.
- `manifests/`: one manifest per candidate, all validated against the shared asset manifest schema.
- [Adaptive-routing contract](../standard/adaptive-routing-contract.md): deterministic workflow-depth selection with explicit risk, uncertainty, critical-gap and side-effect gates.\n- [Decision-ledger contract](../standard/decision-ledger-contract.md): independent cross-domain PoC for evidence-aware facts, unknowns, conflicts and decisions.\n- [Project homepage README contract](../standard/project-homepage-readme-contract.md): a core asset defining domain-neutral homepage information architecture, evidence-backed claims and README quality checks.
- [Asset manifest schema](../schemas/asset-manifest.schema.json) and [example manifest](../templates/asset-manifest.json): contract for an individual reusable asset.
- [Asset interface and lifecycle contract](../standard/asset-contract.md): versioning, dependency, failure, compatibility, rights and promotion requirements.

The current registry contains nine reference-only or rights-review candidates and two independently implemented PoCs. Both PoCs have passing unit tests but have not passed real-host validation or production approval. No asset is currently approved for production selection. `testcase-design-assistant` has a restrictive custom license; `testcase-executor-assistant` and `doc-edit-assistant` had no root license file in the inspected repository trees. Direct source reuse remains blocked until rights are resolved. See the [pinned-source deep-audit record](../standard/reference-project-audit.md) for inspected module dependencies, tests and asset-level decisions.

## Promotion requirements

Before an asset is listed as reusable, record:

- stable asset ID and SemVer version;
- problem solved and non-goals;
- interface, inputs, outputs, validation and failure behavior;
- pinned dependencies and supported host versions;
- source repository, immutable commit, file paths, license and attribution;
- independent tests and evaluation evidence;
- security boundary, permissions and side effects;
- owner, maintenance policy and deprecation path.

Unreviewed extractions remain candidates and MUST NOT be selected by production generation.

## Initial extraction backlog

The first inventory focuses on cross-domain patterns rather than test/document-specific behavior:

| Candidate | Reference source | Potential reusable boundary |
|---|---|---|
| Intake and qualification | testcase-design-assistant | Structured intake, ambiguity, scope and risk gates |
| Adaptive task routing | testcase-design-assistant | Complexity/risk classification and route selection |
| Artifact validation contract | testcase-design-assistant | Output contracts, validation and revision integrity |
| Execution lifecycle/state | testcase-executor-assistant | Guarded state transitions and attempt history |
| Evidence/audit records | testcase-executor-assistant | Traceable action, outcome and evidence records |
| Bounded recovery policy | testcase-executor-assistant | Retry, reconciliation, degradation and escalation |
| Clarification/decision ledger | doc-edit-assistant | Facts, unknowns, conflicts, proposals and user decisions |
| Host packaging adapter | doc-edit-assistant | Host-specific packaging separated from canonical Skill content |

## Extraction rule

The registry records only source locations and abstract candidate contracts. It does not copy source code or claim permission to reuse it. Any implementation must pass rights review or be independently designed and implemented with a clean provenance record, then receive its own tests and approval.

## Independently implemented PoCs

| Asset | Contract and implementation | Current verification | Not yet established |
|---|---|---|---|
| Evidence-aware decision ledger | [Contract](../standard/decision-ledger-contract.md), `scripts/decision_ledger.py`, JSON Schema | Unit and negative-path tests pass in CI | Real Agent use, host installation, production approval |
| Adaptive workflow router | [Contract](../standard/adaptive-routing-contract.md), `scripts/adaptive_router.py`, request/decision schemas | Route precedence, critical-gap and side-effect tests pass in CI | Agent classification quality, real host behavior, production approval |

Both implementations are clean-room PoCs. Their registry status is `independently_reimplemented`, not `approved`; they cannot yet be selected by a production generator.
