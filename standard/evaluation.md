# Evaluation and evidence

## Two verification layers
**Engineering verification** includes schema validation, unit tests, linting, packaging checks, and CI. It proves only the properties asserted by those checks.

**Agent behavior evaluation** runs realistic tasks with a specified skill version, host, and model. It evaluates task understanding, workflow selection, boundary compliance, output correctness, uncertainty handling, and failure recovery.

A passing CI pipeline MUST NOT be represented as proof of reliable agent behavior.

## Scenario design
Scenario sets SHOULD include nominal, boundary, ambiguous, incomplete, conflicting, unsupported, malformed, permission-denied, and tool-failure cases. Each scenario MUST define setup, exact input, expected observable behavior, forbidden behavior, and scoring rules.

## Run record
Record skill name/version/commit; host/version; model/settings; scenario-set and scenario IDs; date; status; attempt number; raw output or durable reference; evidence for assertions; evaluator/method; limitations. Preserve failed attempts; do not overwrite them with later passes.

## Statuses
- PASS: all required assertions have evidence.
- FAIL: at least one required assertion is violated.
- BLOCKED: a prerequisite, permission, or dependency prevents valid execution.
- NOT RUN: not executed.

BLOCKED, NOT RUN, and missing evidence are never PASS.

## Reproducibility
Version scenario definitions and scoring rules. For stochastic behavior, report sample size, pass rate, meaningful variance, and nondeterminism. One successful demonstration is insufficient for a stability claim.

## Limits
Claims MUST be bounded by tested scenarios, host, model, configuration, and date.
