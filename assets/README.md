# Reusable engineering assets

This catalog contains reviewed, versioned building blocks for generated Skills. It is not a dumping ground for copied source files.

## Promotion requirements

Before an asset is listed as reusable, record:
- stable asset ID and version;
- problem solved and non-goals;
- interface, inputs, outputs, and failure behavior;
- dependencies and supported hosts;
- source repository, source commit, license, and attribution;
- tests and known limitations;
- maturity evidence and maintenance owner.

Unreviewed extractions from reference repositories remain candidates and MUST NOT be treated as approved assets.

## Initial extraction backlog

| Candidate | Reference source | Potential reusable boundary |
|---|---|---|
| Intake and testability qualification | testcase-design-assistant | Structured intake, ambiguity and scope gates |
| Adaptive task routing | testcase-design-assistant | Complexity classification and route selection |
| Artifact contract and validation | testcase-design-assistant | Output contract, validation, and revision checks |
| Execution state and evidence protocol | testcase-executor-assistant | State transitions, attempt history, evidence linkage |
| Tool failure and recovery patterns | testcase-executor-assistant | Explicit failure classification and bounded recovery |
| Agent behavior evaluation | testcase-executor-assistant | Scenario runner and behavioral score records |
| Material recognition and traceability | doc-edit-assistant | Source inventory, provenance, content traceability |
| Clarification workflow | doc-edit-assistant | Questions, decisions, incremental updates |
| Host packaging adapters | doc-edit-assistant | Host-specific packaging separated from core skill |

Candidate status means not yet extracted, generalized, license-checked, or independently validated.
