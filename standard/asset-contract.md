# Reusable asset interface and lifecycle contract

## 1. Purpose

A reusable asset is a versioned, independently testable capability or engineering pattern. It is not a copied folder, an undocumented prompt fragment, or a reference to an entire source repository.

The registry entry is descriptive metadata; the asset package must separately contain its implementation (if any), public interface, tests, documentation, dependency declaration, and release notes.

## 2. Stable identity and versioning

- Every asset MUST have a stable namespaced `asset_id` and SemVer version.
- Breaking changes to inputs, outputs, failure semantics, security boundaries, or host behavior require a MAJOR version.
- Backward-compatible optional fields or additive outputs may use MINOR.
- Internal fixes with unchanged public behavior may use PATCH.
- Consumers MUST pin a compatible version range; production builds MUST resolve and record an exact version and content digest.
- Deprecated assets MUST identify a replacement or an explicit sunset plan.

## 3. Public interface contract

Each asset MUST declare:

| Area | Required declaration |
|---|---|
| Purpose | Problem solved and explicit non-goals |
| Inputs | Name, type, required/optional, validation, source/trust expectations |
| Outputs | Name, type, guarantees, provenance and completeness |
| Failure modes | Stable error code, behavior (block/retry/degrade/report/escalate), retryability |
| Dependencies | Name, version constraint, kind, optionality and license |
| Hosts | Codex/Claude target, tested version and unsupported features |
| Security | Permissions, data access, side effects, secret handling and trust boundary |
| Verification | Unit/contract/integration tests, eval cases, evidence and limitations |
| Provenance | Source repository, commit, paths, license review, attribution and authorization |
| Ownership | Maintainer, support policy, deprecation and change history |

An asset MUST NOT hide required behavior in undocumented ambient context. Inputs that materially affect behavior must be explicit.

## 4. Execution semantics

- Validate inputs before side effects.
- Use deterministic behavior for deterministic transformations; reserve model judgment for tasks that genuinely require semantic interpretation.
- Do not silently coerce unknown or conflicting facts into confirmed values.
- Side-effecting operations MUST declare authorization, idempotency and recovery behavior.
- Retry MUST be bounded and safe; unknown outcomes after a side effect require reconciliation before retry.
- A failed dependency MUST produce an explicit failure result, not a fabricated success or silent fallback.
- Partial results MUST identify missing outputs and their downstream impact.

## 5. Compatibility and dependency resolution

- Core asset logic MUST NOT depend on a particular host unless the asset is explicitly a host adapter.
- Host-specific behavior belongs behind an adapter contract.
- Dependency versions MUST be bounded and reproducible; avoid floating latest versions in production.
- External services must declare endpoint/data requirements, permissions, rate limits and outage behavior.
- A host marked `target` is not `tested` or `supported`; those statuses require recorded evidence.

## 6. Provenance and rights gate

- Every source-derived asset MUST record source repository, immutable commit, file paths and license review. Every source file included in an approved asset MUST also record a SHA-256 `file_sha` bound to that exact repository, commit and path; the resolver recomputes and verifies it.
- A missing or ambiguous license is a blocking rights-review state, not permission to copy.
- A restrictive license MUST be honored; do not copy code, prompts, templates, tests or other protected expression into the shared catalog without explicit authorization.
- A clean-room reimplementation requires a separately authored specification, no source-code copying, independent review, and legal/provenance approval before promotion.
- The registry distinguishes `reference_only`, `rights_review_required`, `independently_reimplemented`, `validated` and `approved`. Only `approved` assets may be selected by production generation.
- High-level observations from reference projects may inform questions and independently designed contracts, but are not evidence of implementation permission.

## 7. Promotion gates

| Status | Meaning | Production selection |
|---|---|---|
| candidate | Inventory item; interface or rights incomplete | No |
| reference_only | Design reference only; direct reuse prohibited | No |
| rights_review_required | License/ownership unresolved | No |
| independently_reimplemented | New implementation exists, not fully verified | No |
| validated | Independent tests/evals pass; final governance review pending | No |
| approved | Rights, interface, tests, security, ownership and review gates pass | Yes |
| deprecated | Superseded or no longer maintained | No |

Promotion to `approved` requires:
1. Schema-valid manifest and immutable provenance.
2. Rights clearance for all included material.
3. Independent unit and negative-path contract tests.
4. Integration tests in at least one target host.
5. Security and permission review.
6. Dependency/license inventory.
7. Owner, versioning and deprecation policy.
8. Evidence-linked review record.

## 8. Factory consumption contract

The factory MUST resolve asset dependencies before generation, reject incompatible or unapproved assets, pin exact versions, and emit a lock/provenance record. If no approved asset fits, it should generate a new implementation from the request contract or ask for clarification; it must not silently select a candidate.
