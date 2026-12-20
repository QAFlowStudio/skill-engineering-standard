# Domain-neutral clarification and decision ledger

## Purpose

The ledger preserves the distinction between evidence-backed facts, assumptions, unknowns, conflicts and proposals during a Skill task. It is a generic engineering capability and must not impose a software-development workflow on unrelated domains. Architecture choices derived from these entries are recorded separately using the [Architecture Decision Record contract](architecture-decision-contract.md).

## Entry semantics

| Kind | Meaning | Initial status | Evidence rule |
|---|---|---|---|
| fact | Explicitly supported information | confirmed | At least one source reference is mandatory |
| assumption | A provisional interpretation | open | Must remain distinguishable from a fact |
| unknown | Information not yet established | open | May be critical or non-critical |
| conflict | Sources or statements disagree | open | At least two distinct source references |
| proposal | A suggested option awaiting authority | open | Must not be treated as an approved decision |

An open critical entry blocks readiness for dependent work. An open non-critical entry remains visible but does not automatically block. Resolving or rejecting an item requires a non-empty decision, actor and source record. Facts cannot be overwritten through the resolution operation.

## Clarification interaction

The Agent/host must explain why a question matters, identify its affected scope and criticality, and ask only when the answer can change a decision or acceptance result. Each question uses a stable entry ID. Answers update that entry rather than creating a disconnected replacement. The original request and previous decisions remain available for traceability.

Critical gaps block only dependent work; independent work may continue. When an answer is unavailable, preserve the unknown and either defer the affected scope or report it as BLOCKED. Do not invent an answer or turn a proposal into a fact.

The full question sequencing, authority and incremental-update requirements are defined in the [Architecture Decision and Clarification Interaction Contract](architecture-decision-contract.md).

## Deterministic implementation

`scripts/decision_ledger.py` provides pure in-memory operations:
- create a ledger;
- add validated entries;
- resolve/reject an eligible open item with attribution;
- assess readiness and list remaining gaps.

The module does not read source documents, decide whether evidence is true, infer business policy, persist files, call models or execute external actions. The calling Skill/host is responsible for evidence extraction, user authority and persistence.

## Failure behavior and safety

- Invalid ledgers and duplicate IDs are rejected.
- Facts without evidence references are rejected.
- Conflicts without two distinct sources are rejected.
- Critical open gaps return BLOCKED.
- Missing actor/source/decision prevents resolution.
- No operation silently converts an assumption or proposal into a fact.

## Verification boundary

Unit tests establish deterministic contract behavior only. They do not prove that an Agent correctly extracts facts, asks useful questions, obtains user decisions or handles the ledger correctly in Codex/Claude Code. Those behaviors require versioned Agent scenarios and real host runs.
