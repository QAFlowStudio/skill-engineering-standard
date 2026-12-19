# Domain-neutral adaptive workflow routing

## Purpose

Select the smallest sufficient workflow depth from explicit task signals. This is a deterministic engineering control, not a model confidence score and not a substitute for domain judgment. The router is reusable across professional domains; domain-specific policy must be supplied by the caller and must not be invented here.

## Inputs

The request requires a task ID, complexity (low/medium/high), risk (low/medium/high/critical), uncertainty (none/low/medium/high), count of unresolved critical gaps, and whether external side effects are involved. Missing or malformed signals are rejected rather than guessed.

## Routing rules

| Condition | Route | Status |
|---|---|---|
| One or more unresolved critical gaps | CLARIFY | BLOCKED |
| High/critical risk, high complexity or high uncertainty | DEEP | READY unless a critical gap exists |
| Medium complexity/risk/uncertainty or external side effects | STANDARD | READY unless a critical gap exists |
| All signals low and no side effects | FAST | READY |

Risk and uncertainty cannot be downgraded by a low complexity label. External side effects require human approval and a recovery plan. High/critical risk requires security review. STANDARD and DEEP require regression checks. Every route preserves evidence traceability.

## Deterministic implementation

`scripts/adaptive_router.py` validates requests against a JSON Schema, selects a route using fixed precedence, emits reason codes and required controls, and validates its own output. It does not execute the selected workflow, assess source truth, infer risk from natural language, or grant permissions.

## Verification boundary

Unit tests verify rule precedence, boundaries and invalid inputs. They do not prove an Agent correctly classifies a real task's complexity, risk or uncertainty. L4 requires real Agent scenarios showing that the Agent supplies defensible signals, selects the appropriate route and changes behavior accordingly.
