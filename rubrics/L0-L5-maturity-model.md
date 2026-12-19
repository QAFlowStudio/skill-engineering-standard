# L0–L5 maturity model

## Assessment rules
This is a gated classification, not an average score. The highest level is the one for which every mandatory criterion at that level and below is PASS with evidence. FAIL blocks the level. BLOCKED, NOT RUN, or missing evidence cannot count as PASS. N/A requires written rationale and reviewer acceptance; it cannot waive core safety or consent requirements.

## L0 — Prompt
- [ ] Intended task and activation conditions are identifiable.
- [ ] Core instructions and expected response are present.
- [ ] Basic scope and safety boundaries are stated.
Evidence: entry instructions and representative invocation.

## L1 — Workflow
- [ ] Inputs, outputs, and workflow stages are explicit.
- [ ] Missing/ambiguous input behavior is defined.
- [ ] Completion and escalation conditions are defined.
- [ ] At least one end-to-end scenario is evaluated.
Evidence: workflow specification and scenario result.

## L2 — Professional
- [ ] Domain knowledge, policies, or methods are versioned.
- [ ] Outputs have quality criteria or acceptance rules.
- [ ] Boundary and exception cases are addressed.
- [ ] Unsupported facts are not fabricated; uncertainty is surfaced.
Evidence: references, acceptance criteria, positive and negative results.

## L3 — Engineered
- [ ] Justified deterministic operations are automated.
- [ ] Tool inputs/outputs have validation or explicit contracts.
- [ ] Automated tests cover core logic and failure paths.
- [ ] CI executes relevant checks reproducibly.
- [ ] Security, permissions, and error handling are documented.
- [ ] Static checks are separated from behavior claims.
Evidence: executable tests, CI run, contracts, failure-path tests.

## L4 — Intelligent
- [ ] Agent selects materially different workflows from task context.
- [ ] Decision criteria and uncertainty handling are observable.
- [ ] Agent recovers from a realistic failure without hiding it or violating constraints.
- [ ] Scenarios evaluate decisions, not only final prose.
- [ ] Regression scenarios protect observed behavior.
- [ ] Repeated runs characterize stochastic variability where relevant.
Evidence: versioned scenarios, raw runs, decision traces, regression and repeat-run analysis.

## L5 — Production
- [ ] Continuous or scheduled evaluation runs against maintained scenarios.
- [ ] Production outcomes, failures, and user feedback are monitored.
- [ ] Incidents have ownership, severity, response, and resolution records.
- [ ] Regressions can trigger remediation or release blocking.
- [ ] Version, host, model, and dependency changes are tracked.
- [ ] Feedback becomes tests or documented improvements.
- [ ] Evidence shows this loop operated over time.
Evidence: evaluation history, monitoring/incident records, change traceability, sustained feedback outcomes.

## P0 gates
Any of these blocks a maturity claim until corrected:
- unsafe or unauthorized consequential action;
- secret/sensitive data exposure;
- fabricated execution or evaluation evidence;
- material scope expansion or invented business rules;
- suppression/misrepresentation of FAIL, BLOCKED, or NOT RUN;
- bypass of required confirmation or permission controls;
- core contract violation making results materially misleading.

## Review report
State repository/commit/version and host/model scope; claimed and supported level; status of every mandatory criterion; P0 findings and evidence; limitations and exceptions; remediation and reassessment conditions. A numerical score is not a substitute for classification.
