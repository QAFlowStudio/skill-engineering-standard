# Architecture decision and clarification interaction contract

## Purpose

This contract defines how a Skill Factory records consequential architecture choices and interacts with the requester when material information is missing. It complements the evidence-aware [decision ledger](decision-ledger-contract.md): the ledger tracks facts and unresolved information; an Architecture Decision Record (ADR) records a selected engineering direction and its consequences.

The contract is domain-neutral. Software architecture examples are illustrative, not mandatory for non-software Skills.

## Decision record requirements

Every consequential architecture choice that changes project structure, capability boundaries, dependencies, host compatibility, data handling, security posture or delivery commitments MUST have a reviewable ADR.

An ADR MUST record:
- stable decision ID and task ID;
- context and the problem being decided;
- the selected decision and rationale;
- credible alternatives, including pros and cons;
- positive and negative consequences and material risks;
- constraints and related decision-ledger entries;
- proposal/acceptance/rejection/supersession status;
- approval status and attribution when approval is required;
- creation and decision timestamps.

A proposed ADR is not an approved decision. The factory MUST NOT infer approval from silence, a model-generated recommendation, a successful build or a completed task stage. High-impact or externally consequential choices require explicit human authority. Accepted decisions must record either an approval source or a reason why approval is not required. Superseding a decision must identify the prior ADR; existing records remain immutable.

## Clarification interaction protocol

The Agent/host interaction layer MUST:
1. Extract and cite known facts before asking questions; do not ask the user to repeat information already present in the source material or confirmed ledger.
2. Distinguish facts, assumptions, unknowns, conflicts and proposals. Never silently promote an assumption or proposal to a fact.
3. For each question, provide a stable question/entry ID, the missing information, why it matters, the affected scope, criticality and the decision or verification that would unblock progress.
4. Ask only questions that can change a decision, scope, safety boundary or acceptance result. Combine dependent questions only when the requester can answer them together without ambiguity.
5. Block only work that depends on an unresolved critical gap. Keep independent work moving and preserve non-critical unknowns as visible limitations.
6. Record the answer with its source and actor, update the existing entry by stable ID, and retain the original request and prior decision history.
7. Re-evaluate only affected architecture decisions and downstream work. Do not silently discard previously accepted decisions or regenerate unrelated artifacts.
8. If the requester cannot answer, preserve the gap and choose a safe bounded alternative, defer the affected scope or mark it BLOCKED. Never fabricate a resolution.

## Deterministic implementation boundary

- `schemas/decision-ledger-record.schema.json` and `scripts/decision_ledger.py` validate and manage the evidence-aware ledger.
- `schemas/architecture-decision.schema.json` and `scripts/architecture_decisions.py` validate ADRs and enforce allowed status transitions.
- These deterministic tools do not read source documents, decide whether evidence is true, generate architecture options, ask the user questions or grant approval.
- The Agent/host is responsible for source interpretation, question quality, recommendation reasoning and invoking the deterministic contracts with attributable evidence.

## Failure and integrity rules

- Duplicate IDs, malformed sources and invalid transitions MUST fail closed.
- An accepted ADR without explicit approval or a documented not-required decision MUST be rejected.
- A rejected or superseded ADR MUST NOT be reopened or overwritten; create a new ADR that references the prior record when reconsideration is needed.
- A conflict needs at least two distinct sources; resolving it requires actor, decision and source attribution.
- A critical unresolved ledger entry blocks only dependent decisions and work.
- Existing request snapshots and prior ADR/ledger states MUST be retained for auditability.

## Verification boundary

Schema and unit tests prove record shape and deterministic transition rules only. They do not prove that an Agent identifies the right architecture question, proposes sound alternatives, correctly judges criticality or respects user authority. Those behaviors require versioned scenarios and real Codex/Claude Code runs under the L4 evidence contract.
