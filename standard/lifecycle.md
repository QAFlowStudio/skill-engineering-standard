# Skill lifecycle

## 1. Qualify
Identify users, operating context, task, inputs, outputs, success criteria, constraints, permissions, and failure consequences. Decide whether a reusable skill is justified instead of a prompt, workflow, script, or existing capability.

## 2. Define capability and boundaries
Specify supported and unsupported tasks, assumptions, required user decisions, and escalation conditions. Distinguish supplied facts from inference. MUST NOT fabricate missing business rules or silently expand scope. Re-evaluate the boundary register on every user turn; ask about new or conflicting boundaries, but do not repeatedly ask about unchanged confirmed decisions. Separate in-scope quality improvements from new responsibilities.

## 3. Select architecture
Choose only the components needed: instructions, references, deterministic scripts, model reasoning, and external tools. Every component needs an explicit responsibility and failure behavior.

## 4. Implement
The entry point MUST explain activation, required inputs, workflow, outputs, constraints, and resource references. Supporting resources MUST exist and be discoverable.

## 5. Verify
Use applicable static checks and scenario tests. Cover nominal behavior, boundaries, ambiguity, failure paths, and safety constraints. Separate deterministic validation from agent behavior evaluation.

## 6. Assess maturity
Apply the [L0–L5 rubric](../rubrics/L0-L5-maturity-model.md). Every mandatory gate at the claimed level and below must pass with evidence. Missing evidence is not a pass. N/A requires rationale and reviewer acceptance.

## 7. Release and maintain
Identify version, source commit, supported hosts, limitations, and validation evidence. Track failures, user feedback, host/model compatibility, and dependency drift. Production claims require an operating feedback process, not a one-time test.
