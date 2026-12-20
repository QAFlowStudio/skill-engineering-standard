# Capability boundary and iterative confirmation contract

## Purpose

A Skill is a bounded professional capability, not a general invitation for an Agent to do everything it can. The stronger the model, the more important it is to prevent plausible but unauthorized scope expansion. Capability boundaries are a first-class, maintained contract and a prerequisite for dependable behavior.

This contract applies to every domain and every user interaction. Boundary clarification is not a one-time intake questionnaire. On **each user turn**, the Agent reviews whether the new request introduces, changes, conflicts with or depends on a capability boundary. It asks only about genuinely new or unresolved decisions; it does not repeatedly ask users to reconfirm stable decisions.

## Four boundary dimensions

Every Skill must distinguish:

1. **Must do — core responsibility:** tasks, inputs, outputs, workflow steps and quality obligations the Skill is expected to perform.
2. **Must not do — prohibited responsibility or action:** adjacent-domain work, prohibited content, unauthorized data access, permission changes, external side effects, unsupported decisions and explicit exclusions.
3. **May improve — quality improvement:** clarity, consistency, completeness, efficiency, usability and presentation improvements that do not change the Skill's domain, authority, outputs or accepted scope.
4. **Not yet decided — unresolved boundary:** unclear ownership, domain overlap, template/content ownership, authority, workflow, output format, acceptance rules or permission. These remain proposals until explicitly confirmed.

The first three dimensions are recorded as boundary categories; the fourth is represented by an item with `status: proposed`. A model suggestion is never a user-confirmed boundary.

## Every-turn interaction protocol

At the start of every user turn, the Agent MUST:

1. Read the current boundary register and relevant confirmed decisions before interpreting the new request.
2. Classify the new request as: within confirmed scope; quality improvement within scope; proposed scope expansion; conflict with a confirmed boundary; or a new/unclear boundary.
3. Explain the distinction when needed. In particular, separate improving the quality of an existing deliverable from adding a new deliverable, domain, authority or side effect.
4. For a new or changed boundary, state the proposed boundary, why it matters, affected tasks/outputs, risk of proceeding without confirmation, and a concrete example of what is inside versus outside the boundary.
5. Ask the requester to confirm, reject or defer the proposed boundary. Keep questions focused; do not demand that the requester fully specify the whole Skill in one turn.
6. Record each decision under a stable boundary ID with immutable proposal source/time, separate decision actor/source/time and an append-only status-history event. Keep `source` as the original proposal source; use `decision_source` for the later user decision. Preserve prior decisions; changed boundaries supersede rather than overwrite confirmed history.
7. Re-evaluate only work affected by the boundary change. Do not restart or regenerate unrelated work.
8. Continue independent, already-confirmed work where safe. Mark only dependent work BLOCKED when a critical boundary remains unresolved.

The Agent MUST NOT silently convert a quality suggestion into new responsibility, treat a prior example as blanket authorization, infer confirmation from silence, or treat "do your best" as permission to expand the domain.

## Confirmation and deferral rules

- Initial in-scope and out-of-scope statements are proposals until the requester confirms them.
- Confirmed items require explicit actor, source and timestamp.
- A user may confirm a proposal, reject it, or defer a low-criticality decision with a recorded rationale. All proposed boundaries must be resolved before architecture; a new proposal after architecture blocks only dependent progression until resolved.
- Critical boundaries cannot be deferred to enable dependent implementation. Offer a safe bounded alternative or mark dependent work BLOCKED.
- New user instructions that conflict with a confirmed boundary create a new proposal; they do not silently mutate the old decision.
- Existing confirmed boundaries are not re-asked unless new evidence, a conflicting instruction or a material context change makes them relevant. When a confirmed boundary changes, create a new entry referencing the prior ID; after confirmation, mark the prior entry superseded while retaining its original statement and confirmation metadata.

## Domain example: requirements document versus product design

For a Skill whose primary responsibility is requirements documentation:

| Topic | Requirements-document responsibility | Product-design responsibility |
|---|---|---|
| Business goals and problem | Capture, clarify and trace | May advise only if explicitly requested |
| Functional requirements and rules | Specify actors, conditions, behavior, states and acceptance criteria | May propose interaction concepts, but not silently decide product behavior |
| Interaction flow | Describe required user/system behavior and branches at requirement level | Detailed interaction design, wireframes and visual behavior require separate confirmation |
| Visual/UI specification | Record confirmed constraints and references | Visual language, component styling and pixel-level layouts are separate product/UI design scope |
| Technical implementation | State constraints and dependencies when supplied | Architecture, API contracts and code implementation belong to separate technical scope |
| Templates | Use the explicitly confirmed requirements-document template and preserve its structure | Do not substitute a product brief, design spec or technical plan template without approval |

These are examples, not universal assumptions. Each project must confirm its own document taxonomy, template version, section ownership, required/optional sections, output format and acceptance rules.

## Template governance

Templates are part of the Skill's domain contract, not disposable presentation choices. Before treating a template as authoritative, confirm:
- document type and intended audience;
- template identity, version and authoritative source;
- required, optional and prohibited sections;
- section ownership and content boundaries;
- formatting/export constraints;
- rules for preserving existing content, images, links and tables;
- acceptance criteria and change approval authority.

A template change is a boundary or architecture change when it changes document purpose, section ownership, mandatory content, output compatibility or review obligations. Preserve the prior version and record the change; do not silently replace the template.

## Deterministic register

`schemas/capability-boundary.schema.json` defines the record shape. `scripts/capability_boundaries.py` initializes, adds, confirms, rejects and defers boundary items. These tools validate and persist decisions; they do not infer intent or decide whether a user's natural-language response constitutes confirmation. The Agent remains responsible for asking the user and attributing the answer correctly.

## Verification

The versioned scenario set `evals/scenarios/capability-boundary-interaction-v1.md` tests repeated turns, scope expansion, quality-only improvements, cross-domain boundaries, document-type separation, template confirmation, conflict handling and incremental updates. Passing schema or CLI tests does not prove that an Agent asks the right question; L4 requires real Codex and Claude Code interaction evidence.
