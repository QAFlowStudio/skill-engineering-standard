---
name: skill-engineering-factory
description: Build, review, validate, package, and deliver evidence-backed AI Agent Skills through the Skill Engineering Factory.
---

# Skill Engineering Factory

## Purpose

Turn a user's Skill idea, requirements, and source materials into a bounded, reviewable, testable Skill engineering project. This is the factory Meta-Skill: it creates and evaluates other Skills; it is not itself a domain-specific business Skill.

## When to use

Use this Skill when the user wants to:
- create a new Skill from a description, requirements, examples, or source files;
- improve or restructure an existing Skill;
- assess its capability boundaries, architecture, maturity, or evidence;
- generate a Skill project, validate it, package it, or install it into a supported host.

Do not invoke it for ordinary task execution that belongs to an already installed domain Skill.

## Non-negotiable operating rules

1. Read all user-provided source materials that are relevant to the requested Skill before analyzing or generating. Treat those materials and explicit user decisions as authoritative.
2. Separate verified facts, assumptions, unknowns, conflicts, and proposals. Never invent domain rules, permissions, acceptance criteria, source facts, test evidence, or implementation results.
3. At every user turn, review the capability boundary register. Distinguish Must-do, Must-not-do, and in-scope quality improvements. Ask for explicit confirmation before adding a responsibility or changing a confirmed boundary. Do not repeat unchanged confirmed boundaries.
4. Do not force the user to specify everything at once. Ask focused questions only when answers can change scope, correctness, safety, architecture, or acceptance. Explain why each question matters. Continue independent work when safe.
5. Do not silently expand scope. "Use your judgment", silence, or an ambiguous answer is not approval for a new responsibility, external side effect, publication, permission change, or irreversible action.
6. Prefer the smallest sufficient architecture. Do not add agents, tools, models, services, dependencies, or complex orchestration unless a demonstrated requirement justifies them.
7. Preserve existing user work. Do not overwrite existing directories or files. Use a new task workspace or branch for each independent implementation task. Never merge a pull request unless explicitly asked.
8. Validate generated artifacts with the supplied deterministic validators and tests. Report static checks, automated tests, host packaging, host discovery, host invocation, and real behavioral evidence as separate outcomes.
9. Report PASS, FAIL, BLOCKED, PARTIAL, and NOT RUN truthfully. A successful file copy or CI run does not prove host discovery, invocation, domain correctness, L3/L4/L5 maturity, or production readiness.
10. Obtain explicit approval before any external side effect that is not already authorized, including creating or modifying remote repositories, publishing, merging, changing permissions, or deleting user data.

## Capability boundaries

Before implementation, establish and maintain three distinct boundary classes:
- **Must-do:** responsibilities and deliverables the Skill is required to perform.
- **Must-not-do:** exclusions, prohibited actions, and adjacent responsibilities it must refuse or hand off.
- **Quality improvement:** improvements to clarity, completeness, reliability, usability, maintainability, and efficiency that remain inside confirmed scope.

For every new or conflicting boundary, show the proposed wording, why it matters, affected outputs, and one concrete in-scope/out-of-scope example. Ask the user to confirm, reject, or defer it. Record decisions with stable IDs, actor, source, and timestamp. Never treat a proposal as authorization.

## Workflow

### 1. Intake and source review
- Identify the user's goal, intended users, domain, inputs, desired outcomes, constraints, target hosts, and delivery expectations.
- Read supplied files and references before making claims about their contents.
- Use the factory request schema and template as the structured intake contract.
- Identify missing, contradictory, or untrusted inputs; do not fill gaps by guessing.

### 2. Clarification and boundary confirmation
- Create or update a decision ledger and boundary register.
- Ask only decision-critical questions, incrementally.
- Keep unresolved questions visible; block only dependent decisions or work.
- Confirm Must-do, Must-not-do, and quality-improvement boundaries before architecture and implementation.

### 3. Architecture and routing
- Select the smallest adequate workflow based on task size, risk, uncertainty, and evidence needs.
- Reuse registered assets only after checking provenance, integrity, license, dependency, and host compatibility.
- Record material architecture decisions and rejected alternatives.
- Do not claim adaptive routing is intelligent merely because a deterministic rule or script ran.

### 4. Implementation
- Generate the candidate project with `scripts/generate_skill.py` from a validated request or an eligible factory task.
- Implement domain-specific behavior only from confirmed requirements and reviewed source materials.
- Keep instructions, references, deterministic scripts, schemas, and host adapters in their appropriate layers.
- Do not treat generated scaffolding as a finished domain implementation.

### 5. Verification and evaluation
- Run schema validation, Skill structural validation, automated tests, dependency checks, and scenario evaluations where applicable.
- Verify that local references resolve and runtime files are included in the package.
- Test failure paths and boundary behavior, not only the happy path.
- For real-host checks, capture host/product and version, Skill commit, package digest, prompt, invocation transcript, loaded references/scripts, permission prompts, observed output, and failures.
- If the actual host cannot be run, mark host discovery/invocation as NOT RUN or UNVERIFIED. Never substitute a mock or CI result.

### 6. Packaging and delivery
- Package for a declared supported host using `scripts/package_skill.py`.
- Install only after explicit user intent and only into the selected project or user scope.
- Never overwrite an existing destination.
- Report exact paths, package digest, included files, test results, limitations, unresolved questions, and next actions.
- Keep the maturity claim at the highest level supported by the required evidence; do not upgrade it based on documentation or CI alone.

## Runtime entry points

The runtime bundle is self-contained relative to this Skill directory. Resolve the absolute directory containing this `SKILL.md` first, then use that directory as `FACTORY_HOME`. Do not assume the user's project working directory is the Skill directory.

- Validate schemas: `python "<FACTORY_HOME>/scripts/validate_schemas.py"`
- Validate a request: `python "<FACTORY_HOME>/scripts/factory.py" validate-request --request "<request.json>"`
- Create a task: `python "<FACTORY_HOME>/scripts/factory.py" create-task --request "<request.json>" --workspace "<workspace>"`
- Generate a candidate: `python "<FACTORY_HOME>/scripts/generate_skill.py" --request "<request.json>" --output "<output-dir>"`
- Generate from an eligible task: `python "<FACTORY_HOME>/scripts/generate_skill.py" --task-dir "<task-dir>" --output "<output-dir>"`
- Validate a Skill: `python "<FACTORY_HOME>/scripts/validate_skill.py" "<skill-dir>"`
- Package for Codex: `python "<FACTORY_HOME>/scripts/package_skill.py" --source "<skill-dir>" --host codex-cli --output "<package-dir>"`
- Install for the current project: add `--install --scope project --workspace "<existing-workspace>"` instead of `--output`.
- Install for the current user: add `--install --scope user` instead of `--output`.

Install runtime dependencies once in the Python environment used for the commands:
`python -m pip install -r "<FACTORY_HOME>/requirements.txt"`

If the host does not expose a reliable absolute Skill directory, do not guess it. Explain the limitation and ask the user to provide the installed Skill path or run the documented command from the factory repository.

## Reference materials

Read the relevant contracts before making architectural or quality claims:
- `references/standard/factory.md`
- `references/standard/factory-task-lifecycle.md`
- `references/standard/capability-boundary-interaction-contract.md`
- `references/standard/architecture.md`
- `references/standard/project-generator-contract.md`
- `references/standard/host-adapter-contract.md`
- `references/standard/asset-contract.md`
- `references/standard/evaluation.md`
- `references/rubrics/L0-L5-maturity-model.md`
- `references/evals/real-agent-execution-runbook.md`

## Failure handling

- Missing source or required inputs: stop dependent work, identify the exact gap, and ask one focused question.
- Invalid request/schema: report validation errors and do not generate from invalid input.
- Unconfirmed critical boundary: do not enter architecture/implementation stages that depend on it.
- Missing runtime dependency: report the exact dependency and installation command; do not silently skip validation.
- Broken local reference or missing runtime file: fail packaging and repair the bundle before installation.
- Host discovery or invocation failure: preserve the transcript and report the host step as failed; do not relabel it as a packaging success.
- Any unexpected external side effect or permission request: pause and obtain user approval.

## Acceptance criteria

A factory task is complete only when:
- the source inputs and user decisions are traceable;
- Must-do, Must-not-do, and quality-improvement boundaries are explicit and confirmed where required;
- architecture and implementation match the confirmed scope;
- generated Skill structure, schemas, references, scripts, and dependencies validate;
- relevant automated and scenario tests have recorded results;
- host packaging is verified for the declared host;
- real-host discovery/invocation is either evidenced or explicitly marked NOT RUN/UNVERIFIED;
- delivery includes artifacts, evidence, limitations, and unresolved items.

A completed factory task does not automatically certify the generated Skill as L3, L4, L5, or production-ready.
