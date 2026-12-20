# Software development lifecycle capability profile

## Status and intent

This is a priority capability profile for the domain-neutral Skill Factory. It strengthens software-development Skills across the delivery lifecycle. It does not restrict the factory to software engineering, and it does not assert that every generated Skill must implement every lifecycle stage.

The profile covers product requirements through software delivery and operation, including frontend and backend engineering. Each stage must be selected according to the request, risk, existing systems, permissions and acceptance criteria.

## Lifecycle map

| Stage | Typical inputs | Skill responsibilities | Expected outputs | Required verification |
|---|---|---|---|---|
| 1. Product and requirement discovery | Idea, user feedback, business context, existing product materials | Identify users, problems, goals, scope, constraints, assumptions and measurable outcomes | Problem statement, requirements, acceptance criteria, decision log | Traceability to source materials; unresolved critical questions surfaced |
| 2. Requirement clarification and planning | Draft requirements, stakeholders, dependencies | Resolve ambiguity, identify conflicts, prioritize scope, define milestones and risks | Approved requirement baseline, backlog, delivery plan | User/stakeholder decisions recorded; no invented business rules |
| 3. Architecture and technical design | Approved requirements, system context, non-functional requirements | Design boundaries, components, APIs, data models, security, observability and deployment topology | Architecture decision records, interface contracts, technical plan | Design review, threat/risk review, requirement-to-design traceability |
| 4. Frontend implementation | UX flows, design system, API contracts | Implement UI, state management, accessibility, responsiveness and client-side validation | Frontend code, component tests, build artifacts | Lint/type checks, unit/component tests, accessibility and UI behavior checks |
| 5. Backend implementation | Domain rules, API/data contracts, security constraints | Implement services, APIs, persistence, integrations, authorization and background processing | Backend code, migrations, API contracts and service tests | Unit/integration/contract tests, security checks, data integrity checks |
| 6. Integration and code review | Frontend/backend changes, contracts, dependency changes | Review correctness, maintainability, compatibility, performance and security; resolve integration issues | Reviewed changes, review findings, integration artifacts | Required approvals, static analysis, dependency and secret scanning |
| 7. Testing and quality assurance | Requirements, code, environments, test data | Design and run unit, integration, API, UI, E2E, performance and security checks as applicable | Test plans, automated tests, execution records, defect reports | Requirement coverage, reproducible evidence, explicit FAIL/BLOCKED/NOT RUN |
| 8. Release and deployment | Verified build, release notes, infrastructure configuration | Prepare versioning, packaging, migrations, rollout, rollback and environment promotion | Release candidate, deployment plan, release record | Artifact integrity, environment checks, deployment approval and rollback readiness |
| 9. Operation and maintenance | Production telemetry, incidents, user feedback | Monitor, triage incidents, analyze regressions, manage patches and technical debt | Operational reports, incident records, maintenance backlog | SLO/alert review, incident follow-up, regression tests and verified remediation |

## Cross-cutting engineering controls

Every generated software-development Skill must consider:

- **Security and privacy:** secrets, identity, least privilege, data classification, dependency risk and secure defaults.
- **Reliability:** timeouts, retries, idempotency, partial failure, recovery and graceful degradation.
- **Traceability:** requirements to design, implementation, tests, release and operational evidence.
- **Quality gates:** automated checks plus human review where context or risk requires it.
- **Reproducibility:** pinned dependencies, deterministic builds where feasible, environment documentation and versioned artifacts.
- **Change impact:** identify affected interfaces, data, tests, documentation and downstream consumers.
- **Human authority:** require explicit approval for production changes, destructive operations, external communications, access changes and other consequential side effects.
- **Honest execution reporting:** never mark an unrun stage as passed; preserve partial completion and residual risks.

## Adaptive stage selection

The factory must not force all nine stages into every Skill. It should:
1. identify the requested lifecycle coverage;
2. map capabilities and artifacts to stages;
3. identify omitted stages and explain why they are out of scope;
4. determine which stages are advisory, executable, or approval-gated;
5. choose the minimum sufficient architecture and dependencies;
6. generate tests and evaluation scenarios for the selected stages;
7. report coverage gaps and unverified stages explicitly.

A Skill that only helps write requirements must not claim code generation or deployment. A Skill that generates code must not claim it is production-ready without the relevant tests, review and release evidence.

## Scenario validation\n\nThe initial versioned Agent scenario set is [software-development-lifecycle-v1](../evals/scenarios/software-development-lifecycle-v1.md). It covers end-to-end delivery, narrow-scope stage selection, production-change approval boundaries and truthful failure recovery. Its status is NOT RUN until actual Codex CLI and Claude Code CLI Agent executions are recorded.\n\n## Quality progression

- **L3 — Engineered:** the selected lifecycle scope is implemented as a modular Skill project with contracts, justified tools, tests, CI, security boundaries, documentation, homepage README and host packaging; all mandatory L3 rubric criteria have evidence.
- **L4 — Intelligent:** real Codex CLI and Claude Code CLI Agent runs demonstrate context-sensitive stage selection, observable decisions, requirement fidelity, code quality, test execution, safe failure recovery and truthful delivery reporting for declared scenarios.
- **L5 — Production:** sustained evaluation and operational feedback detect regressions, host/model drift and quality issues; verified improvements feed back into tests, assets and releases over time.

These are specializations of the single L0–L5 maturity rubric, not a second scale. The rubric remains authoritative for cumulative criteria, P0 gates and evidence. A Skill must not claim a level solely because it covers a lifecycle stage or generates the corresponding files.
