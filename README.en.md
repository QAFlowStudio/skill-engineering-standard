# Skill Engineering Standard

[简体中文](README.md) | [English](README.en.md)

<p align="center">
  <strong>Turn AI Agent Skills from prompts into verifiable, maintainable and evolvable engineering projects.</strong>
</p>

<p align="center">
  <img alt="Project status: In development and validation" src="https://img.shields.io/badge/Project%20status-In%20development-orange">
  <img alt="Maturity model: L0 to L5" src="https://img.shields.io/badge/Maturity%20model-L0--L5-blue">
  <img alt="Scope: Cross-domain" src="https://img.shields.io/badge/Scope-Cross--domain-2ea44f">
</p>

This project provides a **cross-domain, evidence-driven engineering standard and foundational factory infrastructure for AI Agent Skills**. It helps turn ideas, requirements and existing materials into Skill projects with clear structure, boundaries, validation and evaluation.

The standard is not limited to software development. Software development is the current priority profile, covering requirements, architecture, frontend/backend implementation, integration and review, testing, release, deployment and maintenance.

> **Current status:** Standard and factory capabilities are under active development and validation. Production readiness and L4 have not been claimed.

## Core capabilities

| Capability | Problem addressed | Engineering assets available |
|---|---|---|
| **Cross-domain Skill Factory standard** | How to turn an idea and source materials into a trackable Skill engineering task | Factory request contract, task lifecycle and CLI |
| **Governed asset reuse** | How to verify provenance, dependencies, rights and compatibility before reuse | Asset registry, manifests, provenance and digest checks, resolution contract |
| **Clear architecture boundaries** | How to avoid placing all logic in prompts or a single script | Lifecycle, architecture, asset interface and host adapter contracts |
| **Adaptive decisions and traceability** | How to distinguish facts, assumptions, unknowns and conflicts, then route work by risk | Decision ledger and adaptive-routing PoCs |
| **Verifiable quality and maturity** | How to demonstrate engineering maturity instead of relying on docs or CI alone | Schemas, validators, scenario evaluations and L0–L5 model |
| **Real-host delivery boundaries** | How to separate canonical Skill capabilities from host-specific packaging | Codex / Claude Code host adapter contract |

## Standard workflow

Identify the input and choose only the steps required by task size, risk and available evidence. Not every Skill must implement every tool or cover every domain lifecycle stage.

```mermaid
flowchart TD
    A["Ideas, requirements or source materials"] --> B["Input recognition and factory request"]
    B --> C["Scope, goals, constraints and unknowns"]
    C --> D["Task routing and engineering approach"]
    D --> E["Asset discovery and reuse review"]
    E --> F["Skill structure, contracts and delivery design"]
    F --> G["Schema / rule / automation validation"]
    G --> H["Real-Agent scenario evaluation"]
    H --> I["Evidence review and maturity decision"]
    I --> J["Feedback, revision and continuous improvement"]
```

**Implementation boundary:** The repository currently provides a factory task CLI, an initial asset resolver, decision-ledger and routing PoCs, schemas and validator tests. A complete end-to-end Skill project generator, host installation adapters, and L4 behavioral evidence from real Codex / Claude Code sessions remain in progress. The diagram describes the target standard workflow; it does not imply every stage is automated today.

## Typical use cases

- **Plan a Skill from scratch:** Capture the goal, users, domain scope and constraints in a structured factory request and track the resulting engineering task.
- **Assess an existing Skill:** Review engineering completeness against lifecycle, architecture, asset and maturity contracts; identify evidence gaps.
- **Reuse existing engineering assets:** Check provenance, version, file digest, dependencies, host compatibility and license status. Unapproved candidates must not be reused in production.
- **Validate complex decisions:** Use the fact/assumption/unknown/conflict ledger and risk-routing PoCs to test clarification, escalation and blocking behavior.
- **Evaluate real Agent behavior:** Record host, model, Skill commit, raw outputs and decision/recovery evidence against versioned scenarios.

## Engineering deliverables and quality gates

A project is not complete merely because files have been generated. At minimum, it should make the following explicit:

- **Scope and inputs:** Goals, users, source materials, constraints, dependencies and non-goals.
- **Engineering structure:** Skill manifest, asset manifests, project layout and host adapter boundaries.
- **Process and decisions:** Facts, assumptions, unknowns, conflicts, approval points and key decision records.
- **Validation results:** Report schema checks, static validation, automated tests and real-Agent scenario outcomes separately.
- **Delivery status:** Accurately distinguish completed, partial, blocked, pending-confirmation and unverified work.

### L0–L5 maturity model

| Level | Capability | Evidence focus |
|---|---|---|
| **L0 — Prompt** | Role and instructions | Clear instruction boundaries |
| **L1 — Workflow** | Explicit process and input/output contract | Followable workflow and identifiable deliverables |
| **L2 — Professional** | Domain knowledge and reusable methods | Domain methods and quality criteria |
| **L3 — Engineered** | Tools, automation and independent checks | Engineering tests and reproducible validation |
| **L4 — Intelligent** | Real Agent decisions, reasoning and exception recovery | Behavioral evidence from real hosts such as Codex and Claude Code |
| **L5 — Production** | Continuous evaluation, monitoring and feedback loop | Production data and continuous improvement records |

Levels are cumulative. **CI PASS does not mean L4, and passing script tests cannot replace real-Agent behavioral validation.** A level must not be awarded when mandatory evidence is missing.

## Boundaries and governance principles

- **Not tied to one domain:** The core standard is cross-domain; specialized capabilities are added through separate profiles.
- **A prompt is not an engineering system:** Instructions, references, deterministic tools, model reasoning and external integrations need clear boundaries.
- **Candidates are not approved assets:** Provenance, license, dependencies, integrity and compatibility must be reviewed.
- **Do not overstate automation:** Planned capabilities, PoCs, implemented tools and real-Agent evaluation results must be distinguished.
- **Preserve human authority:** External side effects, permissions, data access and high-risk operations require explicit approval and recovery boundaries.
- **Documents are not evidence:** Maturity, reliability and host-compatibility claims must trace to verifiable evaluation records.

## Documentation navigation

Choose a starting point by task. Quick-start commands are included here so the homepage remains an introduction rather than a full operating manual.

| I want to… | Start here |
|---|---|
| Understand the overall standard | [Lifecycle](standard/lifecycle.md) · [Architecture](standard/architecture.md) |
| Create and track a Skill engineering task | [Factory standard](standard/factory.md) · [Task lifecycle](standard/factory-task-lifecycle.md) · [Factory request template](templates/factory-request.json) |
| Run the baseline checks | `python -m pip install -r requirements-dev.txt`<br>`python scripts/validate_schemas.py`<br>`python -m pytest -q` |
| Understand asset reuse and rights | [Asset interface contract](standard/asset-contract.md) · [Asset resolution contract](standard/asset-resolution-contract.md) · [Asset registry](assets/registry.json) |
| Plan a software-development Skill | [Software development lifecycle profile](standard/software-development-profile.md) |
| Design host packaging | [Codex / Claude Code adapter contract](standard/host-adapter-contract.md) |
| Evaluate maturity and Agent behavior | [L0–L5 maturity model](rubrics/L0-L5-maturity-model.md) · [Evaluation standard](standard/evaluation.md) · [L4 evidence contract](standard/l4-evidence-contract.md) |
| Review implementation progress | [Implementation roadmap](plans/implementation-roadmap.md) · [Scenario evaluations](evals/scenarios/README.md) |
| Contribute | [Contribution guide](CONTRIBUTING.md) |

## Project status

The current priority is to close the engineering gap between standards, asset governance and deterministic validation on one side, and real-Agent behavioral evidence on the other. The repository remains under development and validation; it has not been declared production-ready. No merge process will begin before production-level gates are met and reviewed.

The normative core is host-neutral. Host-specific installation, packaging and runtime requirements belong in adapters or implementation documentation.

---

<sub>中文文档：[README.md](README.md) · Maturity claims are based on reviewable evidence.</sub>
