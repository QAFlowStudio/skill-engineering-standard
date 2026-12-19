# Skill project generator contract

## Purpose

The deterministic generator creates an initial, reviewable Skill project candidate from either a validated factory request or a validated factory task that has reached the implementation stage, plus optional architecture decision records. It closes the gap between task orchestration and a reproducible project scaffold; it does not generate domain-specific implementation or certify maturity.

## Inputs

- Either a JSON request conforming to the factory request schema, or a factory task directory created by the task CLI.
- When using a task directory, the generator validates task, decision-ledger and capability-boundary records, verifies the immutable request digest and requires the task to have reached implementation. The task cannot advance into architecture while proposed boundaries remain unconfirmed.
- Optionally, a JSON array of ADR records conforming to the architecture decision schema.
- A new output directory and optional project slug.

Every supplied ADR is schema-validated. Duplicate decision IDs are rejected. Proposed ADRs remain proposals and are never promoted automatically.

## Generated artifacts

- SKILL.md: operational entrypoint derived from the request.
- README.md and README.zh-CN.md: English-default bilingual homepages with reciprocal switching and a local rendered SVG workflow.
- skill-manifest.json and its schema: machine-readable identity, declared hosts and conservative L0 maturity claim.
- references/requirements-and-scope.md: request-derived requirements and boundaries.
- references/capability-boundaries.md and factory/boundary-register.json: must-do, must-not-do and quality-improvement boundaries with explicit confirmation status and every-turn review policy.
- docs/capability-boundary-interaction.md, devtools/capability_boundaries.py and evals/scenarios/capability-boundary-interaction-v1.md: portable interaction rules, deterministic register maintenance and domain-boundary evaluation cases.
- docs/architecture-decisions.md: supplied ADRs with their original status.
- evals/scenarios/: an explicitly unrun scenario template, not fabricated domain coverage.
- devtools/validate_project.py, tests and CI: structural and contract checks.
- factory/: request snapshot and digest, generation record, and (when task-driven) task and decision-ledger snapshots plus their schemas.

The generator does not create empty scripts or adapters without a justified consumer. Domain-specific tools, schemas, business logic and host adapters are added only after architecture and permission requirements are confirmed.

## Safety and failure behavior

- Validate the request, task, decision ledger, capability-boundary register and every supplied ADR before creating output. Task snapshots must be regular in-directory files, not symlinks; the request digest is checked by the shared task loader.
- Verify that the task request digest matches the preserved request snapshot.
- Verify that current stage, completed stages and ordered stage history agree; each completed stage must retain existing, in-directory evidence. Evidence is attached to the stage it proves, not the following stage.
- Require a task to reach implementation before task-driven generation. Reject task-driven generation if any boundary proposal remains unconfirmed; a new boundary proposal after architecture also blocks further lifecycle progression until resolved.
- Require a new output path; never intentionally overwrite an existing file, directory or symlink.
- Build in a temporary sibling directory, run the generated structural validator and generated pytest suite, then rename it into place.
- Remove staging output after generation failure.
- Reject path-like project names and duplicate ADR identifiers. Escape request-controlled text in generated Markdown so headings, links, images and HTML cannot alter the generated document structure.
- Do not execute generated Skill instructions, domain scripts or external side effects; only run the factory-authored structural validator and scaffold contract tests during staging checks.
- Record host compatibility as declared unless independently tested.
- Keep the maturity claim at L0; generation is not an L3/L4 certification.

## Usage

Direct request:

    python scripts/generate_skill.py --request templates/factory-request.json --output ./generated/example-skill

From a factory task that has reached implementation:

    python scripts/generate_skill.py --task-dir ./tasks/<task-id> --output ./generated/example-skill

Optional ADR records:

    python scripts/generate_skill.py --request request.json --decisions decisions.json --name example-skill --output ./generated/example-skill

## Current limitations

This is a deterministic scaffold generator, not an autonomous domain analyst or code generator. It does not infer missing business rules, call an LLM, resolve production-approved assets, verify host discovery/invocation, run real Codex/Claude Code sessions or generate L4 evidence.
