# Skill factory standard

## Purpose

The Skill Factory is domain-neutral: it turns an idea, problem statement or source materials from **any professional or personal domain** into a maintainable, testable, host-aware Skill project using approved engineering patterns and evidence gates. The factory must not impose a software-development workflow on domains where it does not fit.

Software development is a **priority capability profile**, not an exclusive scope. For software-focused Skills, strengthen the full lifecycle from requirements and clarification through architecture, frontend/backend implementation, code review, testing, release/deployment, operation and maintenance. It is not merely a prompt writer or a directory copier.

The factory MUST produce a traceable project whose requirements, selected assets, implementation decisions, tests, evaluation results, and maturity claims can be reviewed.

**Capability boundaries are a first-class contract.** Every user turn must re-check confirmed scope, detect new or conflicting boundaries, and distinguish quality improvement from responsibility expansion. Explicit confirmation is required before a new responsibility is adopted; confirmed boundaries are not repeatedly re-asked.

## Relationship to host-native Skill creators

Host-native creators (for example, a coding agent's skill-generation command) help author a skill in that host's conventions. The factory complements them: it supplies cross-host engineering standards, reusable capability assets, project scaffolding, validation, evaluation, provenance, and release governance.

The factory MUST NOT assume that a host-native generated skill is engineered, tested, portable, or production-ready merely because it can be invoked.

## Inputs

A factory request SHOULD capture:
- problem statement, intended users, and business outcome;
- explicit must-do, must-not-do and quality-improvement boundaries, plus unresolved boundary decisions;
- representative inputs and expected outputs;
- in-scope and explicitly out-of-scope tasks;
- workflow complexity, ambiguity, and risk;
- required external tools, data sources, permissions, and side effects;
- target hosts and deployment constraints;
- acceptance criteria and examples;
- expected maintenance owner and operating context.

The factory may accept an incomplete idea as an intake request. It MUST distinguish known facts, assumptions, open questions, and decisions. It MUST NOT invent business rules to fill critical gaps. If unresolved information blocks safe or correct implementation, generate a clarification backlog and a bounded prototype rather than falsely claiming completion.

## Factory pipeline

1. **Intake and qualification** — normalize the idea, identify users/outcomes, classify risk, and decide whether a Skill is appropriate.
2. **Capability decomposition** — break the outcome into capabilities, contracts, inputs/outputs, dependencies, and failure paths.
3. **Architecture selection** — choose a minimal architecture; distinguish deterministic operations from model judgment and external actions.
4. **Asset matching** — search the approved pattern catalog and select only relevant, compatible assets. Record asset IDs, versions, provenance, and adaptations.
5. **Project candidate generation** — create a request-derived, reviewable scaffold with entry instructions, bilingual homepage, manifest, references, supplied ADR records, evaluation starters, structural checks and CI. The initial deterministic implementation is documented in [project generator contract](project-generator-contract.md). This output is a candidate, not an L3 declaration.
6. **Implementation** — fill business-specific behavior from approved requirements. Reused assets MUST remain generic and MUST NOT silently import assumptions from their source project.
7. **Verification** — run static checks, unit/contract tests, security checks, packaging checks, and realistic behavior scenarios. Report each result as PASS, FAIL, BLOCKED, or NOT RUN.
8. **Maturity assessment** — apply the L0–L5 gates using evidence. The factory targets L3 as its default engineering baseline, but may report a lower supported level if required gates fail.
9. **Delivery and handoff** — provide project files, setup instructions, limitations, test/evaluation evidence, asset provenance, and next-step backlog.
10. **Evolution** — collect regressions, user feedback, incidents, host/model changes, and feed verified learnings back into shared assets through review.

11. **Homepage authoring** — generate a truthful, audience-oriented repository README using the [project homepage contract](project-homepage-readme-contract.md). README quality is a first-class deliverable and a core reusable asset; it is not a substitute for implementation or evaluation evidence.

## L3 baseline output contract

A generated L3 candidate MUST include, where applicable:
- a valid Skill entrypoint with activation, input/output, workflow, boundaries, and failure behavior;
- a modular references structure with clear ownership and no duplicated source of truth;
- deterministic scripts only for justified repeatable work, with argument validation and explicit exit behavior;
- machine-readable contracts for important inputs/outputs;
- automated tests for core logic and negative/failure paths;
- a versioned scenario set covering nominal and important edge cases;
- CI that runs the actual checks, not only file-presence checks;
- security and permission boundaries;
- installation, usage, troubleshooting, and limitation documentation;
- a manifest, version, and asset provenance record.

"Where applicable" requires an explicit rationale. A component may be omitted when its absence is justified; the L3 quality gates themselves may not be waived by simply marking components N/A.

## Asset reuse rules

- Reuse by declared interface and compatibility, not by directory similarity.
- Pin asset version or source commit; record license and provenance before redistribution.
- Preserve upstream attribution and license obligations.
- Adapt through documented extension points; avoid copying whole repositories as a default.
- Run asset-specific tests after integration and add integration tests for interactions.
- Keep business-domain policy out of generic infrastructure.
- Shared assets MUST have an owner, purpose, inputs/outputs, dependencies, supported hosts, maturity evidence, version, and deprecation policy.
- An asset with unknown provenance, unsafe permissions, or unverified behavior MUST NOT enter the trusted catalog.

## Pattern catalog categories

The initial catalog should cover:
- intake and requirement qualification;
- task classification and adaptive routing;
- clarification and decision records;
- deterministic validation and artifact generation;
- tool contracts, permissions, and error handling;
- state machines, retries, idempotency, and recovery;
- evidence and audit records;
- output formatting and delivery;
- host compatibility and packaging;
- scenario evaluation, regression, and quality reporting.

## Reuse from the three reference projects

The first catalog extraction should examine:
- testcase-design-assistant: intake/testability, adaptive design depth, template profiles, artifact contracts, revision impact, workbook export, and eval patterns;
- testcase-executor-assistant: execution lifecycle/state, capability contracts, decision layers, recovery, evidence records, and behavior evaluation;
- doc-edit-assistant: material recognition, document-type routing, clarification workflow, traceability, output delivery, and host packaging.

These are candidate sources, not blanket approvals. Each asset must be reviewed for generality, duplication, dependencies, licensing, safety, and independent usefulness before being promoted.

## L3, L4 and L5 quality progression

The factory's default delivery target is **L3 — Engineered** under the single authoritative [L0–L5 maturity rubric](../rubrics/L0-L5-maturity-model.md). A generated candidate must be a complete, independently testable engineering Skill project with contracts, justified tools, tests, CI, security boundaries, host packaging and an evidence-backed project homepage. Generation alone does not establish L3; every mandatory rubric criterion requires evidence. The current generator declares L0 conservatively and does not yet compose approved production assets or implement domain-specific behavior.

**L4 — Intelligent** requires successful real-Agent validation on declared hosts and versions, using representative scenarios. Evidence must include actual invocations, outputs, context-sensitive workflow decisions, uncertainty handling, failure recovery and regression results; unit tests or CI alone are insufficient.

**L5 — Production** requires sustained operation and a closed feedback loop: continuous or scheduled evaluation, outcome monitoring, incident ownership, host/model/version tracking, regression response and verified changes driven by feedback. A generated monitoring configuration is not L5.

There is only one maturity and quality progression in this standard: **L0–L5**. The rubric is authoritative for level names, cumulative criteria, P0 gates and evidence. This section specializes the L3/L4/L5 acceptance evidence for Factory-generated projects; it does not create a second scale or override the rubric. Use L3/L4/L5 consistently in schemas, reports, roadmap items and README claims.

## L4 and L5 progression

L4 requires actual agent runs showing context-sensitive workflow selection, observable decisions, uncertainty handling, and safe recovery. The factory must retain run records and regression scenarios; a generated decision tree or prompt is not sufficient.

L5 requires operation over time: scheduled/continuous evaluation, monitored outcomes, incident ownership, regression response, version/host/model tracking, and evidence that feedback changed tests or implementation. Generating monitoring configuration alone is not L5.

## Quality gates and failure behavior

The factory MUST stop or downgrade its claim when a P0 gate fails, a required input is missing, a tool permission is unavailable, or evidence cannot be produced. It MUST preserve partial work and report exactly what is incomplete. It MUST NOT convert BLOCKED or NOT RUN into PASS.

Every generation run should emit:
- normalized request, unresolved questions and capability boundary register with confirmation state;
- architecture decision record and rationale;
- selected asset manifest with provenance;
- generated file inventory;
- validation and test results;
- maturity assessment with evidence links;
- known limitations and remediation backlog.

## Factory acceptance

The factory itself must be evaluated on a versioned benchmark containing small, medium, complex, ambiguous, incomplete, and high-risk ideas. Measure requirement fidelity, L3 gate pass rate, defects, unsupported assumptions, generated-project maintainability, host compatibility, test quality, and time/token cost. Include negative cases that should be blocked or clarified.

The factory is not production-ready until repeated end-to-end runs produce reviewable projects and its own regression suite protects those outcomes.
