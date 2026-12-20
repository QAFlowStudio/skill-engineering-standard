# Release governance

Use semantic versioning: MAJOR for incompatible normative/schema changes; MINOR for backward-compatible normative additions; PATCH for clarifications that do not alter conformance. Releases MUST publish a changelog and schema versions.

Changes affecting existing assessments MUST include impact and migration guidance. Validators SHOULD reject unsupported schema major versions clearly rather than silently reinterpret them.

A maturity claim MUST identify the evaluated commit, scope, evidence, and reviewer decision. Reassess after material changes to skill, host, model, tools, or operating context.

An exception MUST record criterion, rationale, risk, compensating control, approver, and review/expiry date. It cannot waive legal, platform, or safety obligations.

Deprecations MUST state the replacement or rationale, transition period where practical, and effective removal version.
