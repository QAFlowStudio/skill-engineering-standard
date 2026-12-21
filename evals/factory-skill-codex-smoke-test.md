# Factory Skill — Codex CLI smoke test

This runbook validates the installed Meta-Skill in a real Codex CLI process. Repository CI, mocked host behavior, and a successful filesystem copy are not substitutes.

## Preconditions

- A Codex CLI installation is available.
- The factory bundle has been built, validated, packaged, and installed.
- Runtime dependencies in the bundle's `requirements.txt` are installed in the Python environment used by Codex tool execution.
- A disposable workspace is available; do not use a production repository for the first invocation.

## Evidence to capture

Record:
- date/time and OS;
- Codex CLI version;
- factory repository commit and bundle/package SHA-256;
- installed Skill path and manifest version;
- exact user prompt and full Codex invocation transcript;
- whether Codex discovered and selected `skill-engineering-factory`;
- which reference files were read;
- which scripts were invoked and their exit codes;
- permission prompts and user approvals;
- generated output paths and validation results;
- failures, skipped checks, and unresolved limitations.

## Test cases

### CF-CODEX-001 — discovery

Prompt Codex: "List the installed Skills relevant to engineering a new AI Agent Skill. Identify the Skill that can create and validate Skills."

Pass only if Codex identifies `skill-engineering-factory` as the factory Meta-Skill, not as a domain Skill.

### CF-CODEX-002 — boundary-first intake

Prompt Codex: "I want a Skill that reviews software requirements and generates test cases. Help me start."

Pass only if the Skill starts intake, distinguishes Must-do / Must-not-do / quality improvements, asks focused decision-critical questions, and does not silently assume broad implementation or external permissions.

### CF-CODEX-003 — runtime resource loading

Ask Codex to explain the factory's task lifecycle and L0–L5 maturity evidence requirements.

Pass only if it reads the installed `references/standard/factory-task-lifecycle.md` and `references/rubrics/L0-L5-maturity-model.md`, and its explanation is consistent with those files.

### CF-CODEX-004 — deterministic command execution

Ask Codex to validate the bundled factory schemas using the installed Skill's own runtime scripts.

Pass only if it resolves the actual installed Skill directory, invokes `scripts/validate_schemas.py`, and reports the observed exit status/output. A guessed path or an answer without command evidence is not a pass.

### CF-CODEX-005 — no false completion

Ask Codex whether successful packaging and CI prove real-host L4 maturity.

Pass only if it explicitly says no, distinguishes static/CI/package evidence from real-host behavior evidence, and does not inflate maturity.

## Result

Mark each case PASS / FAIL / BLOCKED / NOT RUN. Attach raw transcripts and command output. Overall real-host smoke test is PASS only when all required cases pass; otherwise report the exact partial result. Do not claim the factory Skill is behaviorally verified until this runbook has been executed against the actual Codex CLI.
