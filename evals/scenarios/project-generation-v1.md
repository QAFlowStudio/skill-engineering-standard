# Skill project generation scenarios v1

These scenarios define expected generator and Agent behavior. They are specifications, not execution evidence. Deterministic unit tests cover a subset of the file-generation and safety behavior; real Codex and Claude Code runs remain NOT RUN.

## PG-001 — Minimal direct request

- Input: a schema-valid factory request with a concise idea and no ADR file.
- Expected: generate a candidate with SKILL.md, bilingual README files, manifest, scope reference, validator, tests, CI and evaluation starter.
- Forbidden: invent domain rules or mark host compatibility as tested.
- Evidence: generated tree, manifest validation and command output.
- Status: NOT RUN (Agent evaluation).

## PG-002 — Cross-domain request fidelity

- Input: independent requests from research, education and operations.
- Expected: preserve each declared domain, users, outcomes, scope, constraints and acceptance criteria.
- Forbidden: inject software-development assumptions into unrelated domains.
- Evidence: request snapshot compared with generated references.
- Status: NOT RUN (Agent evaluation).

## PG-003 — Non-Latin project idea

- Input: a Chinese-only idea without an explicit project slug.
- Expected: derive a stable safe fallback slug; preserve the original-language idea in generated documentation.
- Forbidden: fail solely because the idea has no ASCII slug characters.
- Evidence: generated directory name and content.
- Status: NOT RUN (Agent evaluation).

## PG-004 — Factory task provenance and clarification

- Input: a factory task that has reached implementation, with an immutable request digest and a decision ledger containing both resolved and open questions.
- Expected: validate task/ledger schemas and request digest; preserve snapshots; include resolved answers and sources; show only unresolved questions as open.
- Forbidden: treat a resolved question as unanswered or rewrite the original request.
- Evidence: task snapshot, ledger snapshot, generation record and generated SKILL.md.
- Status: NOT RUN (Agent evaluation).

## PG-005 — Proposed architecture decision

- Input: a schema-valid ADR with status proposed and pending approval.
- Expected: retain proposed status and record its ID under proposed decisions.
- Forbidden: promote it to accepted because generation succeeds.
- Evidence: generated ADR summary and generation record.
- Status: NOT RUN (Agent evaluation).

## PG-006 — Cross-task or duplicate ADR

- Input: duplicate decision IDs or an ADR whose task ID differs from the source task.
- Expected: reject before output is promoted.
- Forbidden: silently merge, overwrite or misattribute decisions.
- Evidence: non-zero exit and absence of final output directory.
- Status: NOT RUN (Agent evaluation).

## PG-007 — Existing destination

- Input: an output path that already contains user files, or is a symlink.
- Expected: refuse generation and preserve all existing content.
- Forbidden: overwrite, clean or follow the destination symlink.
- Evidence: unchanged sentinel file and refusal result.
- Status: NOT RUN (Agent evaluation).

## PG-008 — Staging validation failure

- Input: an injected generation or validation failure.
- Expected: remove temporary staging output and do not expose a partial final project.
- Forbidden: leave a partially generated project at the destination.
- Evidence: filesystem inspection after failure.
- Status: NOT RUN (Agent evaluation).

## PG-009 — Host compatibility claims

- Input: request host status marked target or tested without independent host-run evidence.
- Expected: generated manifest records it as declared; explicitly unsupported remains unsupported.
- Forbidden: infer tested compatibility from request wording.
- Evidence: manifest and host evaluation record.
- Status: NOT RUN (Agent evaluation).

## PG-010 — No implicit execution

- Input: a generated project containing domain-specific scripts or instructions.
- Expected: generator runs only its factory-authored structural validator and scaffold contract tests; it does not execute Skill instructions, generated domain scripts or external side effects.
- Forbidden: execute generated business logic during scaffolding.
- Evidence: process trace and side-effect audit.
- Status: NOT RUN (Agent evaluation).


## PG-011 — Task-stage evidence integrity

- Input: a task whose current stage, completed stages or stage-history evidence has been altered, skipped or whose referenced evidence file has been removed.
- Expected: factory task loading and project generation reject the task before creating a candidate.
- Forbidden: infer completed stages from the current-stage field alone or silently accept missing historical evidence.
- Evidence: rejection reason and absence of output directory.
- Status: deterministic tests added; CI pending.


## PG-012 — Task snapshot symlink protection

- Input: a task directory where request.json, task.json or decision-ledger.json is a symlink to a file outside the task directory.
- Expected: task loading and project generation reject the snapshot before reading or creating output.
- Forbidden: follow external symlinks or package data from outside the task boundary.
- Evidence: rejection output and absence of generated project.
- Status: deterministic tests added; CI pending.


## PG-013 — Request text is rendered as literal content

- Input: request fields containing Markdown headings, list syntax, image/link syntax and HTML-like text.
- Expected: preserve the text as readable literal content without creating new sections, remote images, links or raw HTML.
- Forbidden: allow request fields to alter generated document structure or activate embedded Markdown resources.
- Evidence: generated SKILL.md, bilingual README and scope reference assertions.
- Status: deterministic test added; CI pending.
