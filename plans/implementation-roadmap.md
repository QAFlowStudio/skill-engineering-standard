# Skill Factory implementation roadmap

This roadmap is the execution backlog for evolving the standard repository into a production-capable Skill Factory. Statuses describe repository implementation, not maturity certification.

## Delivery principles

- Keep the core domain-neutral; the three QAFlowStudio Skills are reference samples, not the product boundary.
- Treat Codex and Claude Code as first-class host targets; preserve one canonical Skill package and isolate host adapters.
- Do not directly reuse reference source code until rights are cleared. Prefer independently specified and implemented assets when rights are unknown.
- L3 is the default engineering target, but only passed gates and evidence can support an L3 claim.
- Execute one task at a time on `feat/standard-v1.0-foundation`; no PR or main-branch changes before production readiness.

## Backlog

| ID | Task | Depends on | Status | Acceptance evidence |
|---|---|---|---|---|
| SF-001 | Inventory the three reference repositories, immutable commits, engineering layers and license files | — | Complete | Repository trees and source commit IDs recorded in `assets/registry.json` |
| SF-002 | Define reusable asset identity, interface, dependency, version, provenance and promotion contracts | SF-001 | Complete | Asset manifest/registry schemas, templates and contract; CI schema validation |
| SF-003 | Build evidence-gated task creation, clarification ledger and stage progression | SF-002 | Complete (initial CLI) | `scripts/factory.py`; task/ledger schemas; tests for validation, clarification gates, path traversal and completion |
| SF-004 | Deep-audit candidate source files, runtime dependencies, tests, security boundaries and rights for each reference asset | SF-001 | In progress | Per-asset review records with source path/commit, dependency inventory, license disposition and independent test plan |
| SF-005 | Specify and implement two clean-room, cross-domain PoC assets | SF-002, SF-004 | Planned | Independent implementations, public contracts, positive/negative tests and evidence; no copied restricted source |
| SF-006 | Implement approved-asset resolver and deterministic dependency lock | SF-002, SF-005 | Planned | Rejects unapproved/incompatible assets; pins exact versions and content digests; reproducible resolution tests |
| SF-007 | Define architecture decision records and interactive clarification contracts | SF-003, SF-004 | Planned | Schema-valid decisions, explicit known/unknown/conflict/proposed states, critical-gap gates and round-trip tests |
| SF-008 | Build project generator for complete Skill engineering candidates | SF-005, SF-006, SF-007 | Planned | Generates Skill entrypoint, references, justified scripts, contracts, tests, evals, CI, docs and manifest from a task |
| SF-009 | Implement Codex and Claude Code packaging/install adapters | SF-008 | Planned | Isolated install, discovery, explicit invocation, resource loading and package integrity tests on declared host versions |
| SF-010 | Build factory benchmark and maturity evidence reporting | SF-008, SF-009 | Planned | Versioned simple/medium/complex/ambiguous/incomplete/high-risk cases; raw runs, scorecards and honest L0-L5 gates |
| SF-011 | Pilot the factory against unrelated domains and revise failure cases | SF-010 | Planned | Multiple end-to-end generated projects; defects, unsupported assumptions, host compatibility and cost tracked |
| SF-012 | Establish continuous evaluation and feedback loop toward L5 | SF-011 | Planned | Scheduled regression, ownership, incident handling, host/model drift and verified feedback changes |

## Current execution boundary

Completed work establishes the asset registry contract and the first task orchestration CLI. It does **not** yet implement model-assisted architecture design, approved asset resolution, complete project generation, host installation, real Agent evaluation or L3 delivery certification.

Next execution task: **SF-004 — complete the per-asset deep audit and rights/provenance review**. Only after the audit should PoC implementation and asset resolver work begin.
