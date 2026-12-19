# Domain-neutral clarification and decision ledger

## Purpose

The ledger preserves the distinction between evidence-backed facts, assumptions, unknowns, conflicts and proposals during a Skill task. It is a generic engineering capability and must not impose a software-development workflow on unrelated domains.

## Entry semantics

| Kind | Meaning | Initial status | Evidence rule |
|---|---|---|---|
| fact | Explicitly supported information | confirmed | At least one source reference is mandatory |
| assumption | A provisional interpretation | open | Must remain distinguishable from a fact |
| unknown | Information not yet established | open | May be critical or non-critical |
| conflict | Sources or statements disagree | open | At least two distinct source references |
| proposal | A suggested option awaiting authority | open | Must not be treated as an approved decision |

An open critical entry blocks readiness. An open non-critical entry remains visible but does not automatically block. Resolving or rejecting an item requires a non-empty decision, actor and source record. Facts cannot be overwritten through the resolution operation.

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
