# Skill Factory implementation roadmap

This roadmap is the execution backlog for evolving the standard repository into a production-capable Skill Factory. Statuses describe repository implementation, not maturity certification.

## Delivery principles

- Keep the core domain-neutral for any professional domain; the three QAFlowStudio Skills are reference samples, not the product boundary.
- Treat software development as the priority capability profile: requirements through frontend/backend implementation, testing, release, deployment and maintenance.
- Treat the README homepage information architecture, rendered-image workflow diagrams, evidence-based claim validation and concise locale-based homepage switching as first-class reusable assets and required delivery artifacts.
- Treat Codex and Claude Code as first-class host targets; preserve one canonical Skill package and isolate host adapters.
- Do not directly reuse reference source code until rights are cleared. Prefer independently specified and implemented assets when rights are unknown.
- L3 is the default engineered-delivery target; L4 requires real Agent behavior evidence; L5 requires sustained production and feedback-loop evidence. Use the single authoritative L0–L5 rubric throughout; Factory-specific criteria specialize, but do not replace, that rubric.
- Execute one task at a time on `feat/standard-v1.0-foundation`; no PR or main-branch changes before production readiness.

## Backlog

| ID | Task | Depends on | Status | Acceptance evidence |
|---|---|---|---|---|
| SF-001 | Inventory the three reference repositories, immutable commits, engineering layers and license files | — | Complete | Repository trees and source commit IDs recorded in `assets/registry.json` |
| SF-002 | Define reusable asset identity, interface, dependency, version, provenance and promotion contracts | SF-001 | Complete | Asset manifest/registry schemas, templates and contract; CI schema validation |
| SF-003 | Build evidence-gated task creation, clarification ledger and stage progression | SF-002 | Complete (initial CLI) | `scripts/factory.py`; task/ledger schemas; tests for validation, clarification gates, path traversal and completion |
| SF-004 | Deep-audit candidate source files, runtime dependencies, tests, security boundaries and rights for each reference asset | SF-001 | Initial static audit recorded; deeper security/dynamic review remains | [Per-asset audit](../standard/reference-project-audit.md) records pinned sources, observed imports/dependencies, source-test locations, rights disposition and clean-room verification needs |
| SF-013 | Productize the README homepage design system as a core asset and build README evidence/link/render validation | SF-001, SF-002 | Rendered SVG workflow standard, English-default/locale-suffixed bilingual homepage convention and validator implemented; GitHub visual review remains | Homepage contract, versioned image asset, SVG XML/safety checks, Mermaid prohibition, local link/anchor checks, claims evidence and [README scenarios](../evals/scenarios/project-homepage-readme-v1.md); still requires desktop/mobile GitHub rendering review and semantic claim review |
| SF-014 | Expand the software-development profile across requirements, frontend/backend, code review, testing, release, deployment and operations | SF-002, SF-007 | Lifecycle profile and versioned scenario set defined; Agent runs/PoC remain | Lifecycle coverage map, stage contracts and [scenario set](../evals/scenarios/software-development-lifecycle-v1.md) covering E2E delivery, scope routing, production approval and failure recovery; still requires real host runs and an executable PoC |
| SF-005 | Specify and implement two clean-room, cross-domain PoC assets | SF-002, SF-004 | Complete (initial PoCs) | [Decision ledger](../standard/decision-ledger-contract.md) and [adaptive router](../standard/adaptive-routing-contract.md), independent implementations, public schemas/contracts, positive/negative tests and passing CI; no copied reference source. Real host behavior remains unverified and is tracked under SF-009/SF-010 |
| SF-006 | Implement approved-asset resolver and deterministic dependency lock | SF-002, SF-005 | Initial resolver/lock implemented; CI verified; no approved production asset exists yet | Rejects unapproved/incompatible assets; pins exact versions, manifest/source digests and source provenance; path, rights, host, version and reproducibility tests. Transitive asset dependencies and external package installation remain out of scope |
| SF-007 | Define architecture decision records and interactive clarification contracts | SF-003, SF-004 | Initial ADR schema/template, guarded status transitions and interaction contract implemented; Agent interaction and real-host behavior remain unverified | Schema-valid ADRs, explicit approval attribution, immutable status transitions, known/unknown/conflict/proposed states, critical-gap gates, incremental update tests and real-host scenarios |
| SF-008 | Build project generator for complete Skill engineering candidates, including evidence-backed project homepage README | SF-005, SF-006, SF-007, SF-013 | Planned | Generates Skill entrypoint, references, justified scripts, contracts, tests, evals, CI, homepage README, docs and manifest from a task |
| SF-009 | Implement Codex and Claude Code packaging/install adapters | SF-008 | Planned | Isolated install, discovery, explicit invocation, resource loading and package integrity tests on declared host versions |
| SF-010 | Build factory benchmark and L3/L4/L5 evidence reporting | SF-008, SF-009, SF-013, SF-014 | L4 evidence contract, schema, template and structural validator implemented; real host runs not performed | Versioned cases across unrelated domains, decision-ledger/routing behavior, README quality and the software lifecycle; raw runs, decision traces, repeated-run analysis, scorecards and honest L3/L4/L5 gates |
| SF-011 | Pilot the factory against unrelated domains and revise failure cases | SF-010 | Planned | Multiple end-to-end generated projects; defects, unsupported assumptions, host compatibility and cost tracked |
| SF-012 | Establish continuous evaluation and feedback loop toward L5 | SF-011 | Planned | Scheduled regression, ownership, incident handling, host/model drift and verified feedback changes |

## Current execution boundary

Completed work establishes the asset registry contract, the first task orchestration CLI, two independently implemented cross-domain PoCs, an initial approved-asset resolver/content lock, evidence-aware clarification ledger, initial ADR validation and a structural L4 evidence gate. It does **not** yet implement model-assisted architecture design, approved production asset resolution, complete project generation, host installation, real Agent evaluation or L3 delivery certification.

Next execution tasks: continue **SF-004 — extend the initial per-asset static audit with security-boundary and dynamic dependency verification**; complete SF-007 with real Agent clarification and decision scenarios; extend SF-006 with transitive dependency semantics only if required by real asset graphs; continue SF-013 GitHub-rendered desktop/mobile review and SF-014 executable lifecycle PoC/real-host evaluation. Do not claim L3 until the generated project passes every applicable mandatory L3 acceptance gate with evidence; do not claim L4 without reviewed real-Agent evidence on both declared hosts.
