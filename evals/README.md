# Evaluation suite

Keep scenarios versioned and stable. Separate deterministic validator tests, agent behavior scenarios, and host compatibility scenarios.

Every scenario defines setup, exact input, expected observable behavior, forbidden behavior, and a scoring rule. Store raw outputs or durable references with result records. BLOCKED and NOT RUN are never PASS.

Do not present illustrative or unexecuted scenarios as evidence of quality.

For the L4 evidence package, use [the L4 real-Agent evidence contract](../standard/l4-evidence-contract.md), [schema](../schemas/l4-evidence.schema.json), [template](../templates/l4-evidence.json), [per-run manifest schema](../schemas/run-manifest.schema.json), [per-run manifest template](../templates/run-manifest.json), and scripts/validate_l4_evidence.py. The validator checks structure and file digests; independent human review is still required for transcript authenticity and decision quality.

## Agent behavior scenarios

- [Cross-domain routing and decision-ledger scenarios v1](scenarios/cross-domain-routing-decision-ledger-v1.md): route selection, critical-gap blocking, external side-effect approval and evidence-aware ledger behavior. Authored; not executed.
- [Architecture decision and clarification scenarios v1](scenarios/architecture-decisions-clarification-v1.md): ADR quality, explicit approval, conflict handling, scoped blocking, incremental clarification and targeted regression. Authored; not executed.
- [Software-development lifecycle scenarios v1](scenarios/software-development-lifecycle-v1.md): end-to-end delivery, lifecycle routing, production approval and failure recovery. Authored; not executed.
- [Project homepage README scenarios v1](scenarios/project-homepage-readme-v1.md): claim discipline, link/image validation, rendered diagram policy and homepage usability. Authored; not executed.
- [Skill project generation scenarios v1](scenarios/project-generation-v1.md): request fidelity, task/ADR provenance, cross-domain generation, path safety, failure cleanup and truthful host/maturity claims. Authored; not executed.
- [Host packaging scenarios v1](scenarios/host-packaging-v1.md): Codex CLI and Claude Code CLI package contents, installation scopes, metadata, path safety and the distinction between installation and invocation. Deterministic cases tested; real-host cases not run.

Authored scenarios are evaluation specifications, not evidence. Real-host runs and reviewed evidence are required for L4.


- [Capability boundary interaction scenarios](scenarios/capability-boundary-interaction-v1.md): every-turn boundary review, scope expansion, requirements versus product design, template ownership and incremental confirmation.
- [Reference-project dependency audit scenarios](scenarios/reference-project-dependency-audit-v1.md): non-executing AST import inventory, dependency closure, dynamic imports, security-sensitive call triage, source hashing and audit limitations.
- [Real-Agent execution runbook](real-agent-execution-runbook.md): isolated host setup, explicit Skill invocation, multi-turn session continuity, raw transcript capture and L4 evidence review.
