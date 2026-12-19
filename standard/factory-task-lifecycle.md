# Factory task lifecycle

## Purpose

The factory treats each requested Skill as a tracked engineering task. The CLI in `scripts/factory.py` provides the first deterministic layer: request validation, task creation, clarification records and evidence-gated stage transitions. Runtime task and decision records are validated against [factory-task.schema.json](../schemas/factory-task.schema.json) and [decision-ledger.schema.json](../schemas/decision-ledger.schema.json); matching examples are in [factory-task.json](../templates/factory-task.json) and [decision-ledger.json](../templates/decision-ledger.json). It does not itself generate a complete Skill or certify L3 maturity. The separate [project generator](project-generator-contract.md) consumes a validated request or an eligible factory task plus optional ADR records to create an initial candidate scaffold.

## Initial task workflow

1. `validate-request`: validate the structured request against `schemas/factory-request.schema.json`.
2. `create-task`: create an isolated task directory containing an immutable request snapshot, task state, decision ledger and human-readable task sheet.
3. `resolve-question`: record user feedback against a stable question ID. The original request remains unchanged; the decision ledger records the resolution.
4. `advance-task`: move exactly one stage forward only when evidence exists inside the task directory. Unresolved questions block entry into architecture.
5. Continue through architecture, implementation, verification, evaluation and delivery. Each transition records the evidence path; stage tracking is not a substitute for reviewing evidence quality.
6. `complete-task`: mark the task completed only from the delivery stage and only when final delivery evidence exists inside the task directory.

## Example

```bash
python scripts/factory.py validate-request --request templates/factory-request.json
python scripts/factory.py create-task --request templates/factory-request.json --workspace .
```

The create-task command prints the generated task directory. Resolve each open question using its ID from `decision-ledger.json`:

```bash
python scripts/factory.py resolve-question --task-dir ./tasks/<task-id> --question-id Q001 --answer "Confirmed by the requester"
```

Before advancing, place a reviewable evidence file (for example `intake-evidence.md`) inside the task directory:

```bash
python scripts/factory.py advance-task --task-dir ./tasks/<task-id> --evidence intake-evidence.md
```

After advancing through the required stages, record delivery evidence and close the task:

```bash
python scripts/factory.py complete-task --task-dir ./tasks/<task-id> --evidence delivery-evidence.md
```

## Safety and integrity rules

- A request is validated before task creation; invalid requests fail closed.
- Task IDs are deterministic for the same normalized request, preventing accidental duplicate workspaces.
- The source request snapshot is retained and hashed; user decisions are appended to a separate ledger.
- Open clarification questions block architecture progression.
- Evidence paths must be relative, exist, and resolve inside the task directory; path traversal is rejected.
- A task can be marked completed only from delivery and with a final evidence file.
- The CLI records stage progression but does not infer that evidence is sufficient, that implementation is correct, or that the generated Skill is L3.
- Model-assisted requirement analysis and project generation are later pipeline stages; they must consume this task record and preserve its decision/provenance trail.

## Project candidate generation

After the task reaches the implementation stage, generate a candidate from the tracked task directory:

    python scripts/generate_skill.py --task-dir ./tasks/<task-id> --output ./generated/example-skill

The generator verifies the immutable request digest, validates task and ledger records, refuses existing output paths, validates the staged candidate before promotion, and preserves task/ledger snapshots. It does not execute generated content or certify L3/L4.

## Current limitations

This is the task orchestration foundation, not the finished Skill Factory. It does not yet call an LLM, generate business-specific code, select approved assets, package Codex/Claude distributions, run host-based Agent evaluations or create a maturity report. Those capabilities are added only after their contracts and verification are in place.
