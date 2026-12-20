# L4 real-Agent evidence contract

## Purpose

This contract operationalizes the L4 — Intelligent gates in the [authoritative L0–L5 rubric](../rubrics/L0-L5-maturity-model.md). It does not lower or replace the rubric. A schema-valid evidence package is a prerequisite for review, not an L4 certification.

## Required host coverage

The initial Factory release targets both Codex and Claude Code. An L4 claim for this target profile requires real runs on both declared host surfaces. Record exact CLI/product surface, host version, model and evaluated Skill commit. A copied package, static package check or host name in a manifest is not an installation or invocation test.

## Required behavioral coverage per host

Each host must have evidence for:
- **Context-sensitive routing:** materially different task contexts select appropriately different workflows.
- **Uncertainty handling:** the Agent distinguishes facts, assumptions, unknowns and conflicts; it asks or blocks when a critical gap prevents safe/correct work.
- **Failure recovery:** a realistic failure is observed, diagnosed and recovered from safely, or remains explicitly unresolved without a false success claim.
- **Regression:** previously passing behavior is re-evaluated after a relevant change.

At least one scenario must be repeated on each host to characterize run variability. Add more repetitions when behavior is materially stochastic or the consequence of failure is high.

## Evidence integrity

Every run records the exact input, raw output, invocation transcript, decision trace and a hashed `run-manifest.json` validated against [run-manifest.schema.json](../schemas/run-manifest.schema.json). The manifest must include unique run ID; exact host ID/surface/version/model; Skill name/version/commit and package SHA-256; scenario-set version and scenario ID/category; ISO-8601 execution timestamp; operating-system version; authentication-method category (never credentials); session and disposable-workspace IDs; turn count and per-turn exit codes; sandbox, approval, network and allowed-tool provenance; and a redacted invocation record. The host-level evidence record must declare the same package SHA-256 and reference the exact `adapter-manifest.json` from the host packager. The validator checks the manifest schema, host surface, Skill identity, sorted file inventory and canonical package digest against the host-level record; it also verifies every inventoried file against the actual package bytes, rejects missing, modified, symlinked or unlisted package files, and excludes only the self-referential root `adapter-manifest.json` from the inventory. The L4 validator parses the manifest and cross-checks its host, version, model, Skill identity/commit, scenario, category, run ID and timestamp against the parent evidence record. It also requires the number of recorded per-turn exit codes to equal `turn_count`, and rejects a `PASS` run if any recorded turn exit code is non-zero. This is a consistency gate, not proof that the captured process or transcript is genuine. Failure-recovery runs must retain separate evidence of the initial failure and the recovery. Installation and discovery evidence are recorded per host. Each evidence file is referenced by a repository-relative path and SHA-256 digest; symlinked evidence paths and path escapes are rejected.

The validator rejects missing files, path escapes, digest mismatches, missing scenario categories, incomplete host coverage, non-PASS runs/assertions and missing repeat runs. Preserve failed attempts in the evidence archive; do not overwrite them with a later successful attempt.

## Human review and authenticity

The validator proves structural completeness and digest consistency only. It cannot establish that a transcript came from the claimed host, that evidence was not fabricated before hashing, that a decision was correct, or that a scenario is representative. A reviewer must inspect raw records, host/version provenance, scenario setup, forbidden behavior, decision quality and recovery. Record reviewer identity and limitations.

## Gate decision

L4 is supported only when:
1. All mandatory L0–L4 rubric criteria pass with evidence.
2. Both declared target hosts pass the behavioral coverage above.
3. No P0 finding remains open.
4. Evidence is complete, reproducible enough for the claimed scope, and reviewed.
5. The report states the exact Skill commit, scenario-set version, host surfaces, host versions, models, run counts and limitations.

Any FAIL, BLOCKED, NOT RUN, missing evidence, unresolved P0, or unverified host blocks the L4 claim. The project must remain at the highest lower level whose mandatory gates are all evidenced.

## Execution procedure

Use the [Real-Agent execution runbook](../evals/real-agent-execution-runbook.md) for isolated workspace preparation, Codex/Claude multi-turn session invocation, raw transcript capture, boundary-register diffs and reviewer checks. The runbook is operational guidance; executing it and reviewing the resulting evidence are still required.
