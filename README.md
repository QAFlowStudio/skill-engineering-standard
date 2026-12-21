# Skill Engineering Standard

[English](README.md) | [简体中文](README.zh-CN.md)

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
| **Cross-domain Skill Factory standard** | How to turn an idea and source materials into a trackable Skill engineering task | Factory request contract, task lifecycle CLI and initial project generator |
| **Governed asset reuse** | How to verify provenance, dependencies, rights and compatibility before reuse | Asset registry, manifests, provenance and digest checks, resolution contract |
| **Clear architecture boundaries** | How to avoid placing all logic in prompts or a single script | Lifecycle, architecture, asset interface and host adapter contracts |
| **Iterative capability boundaries** | How to keep a Skill focused as new requests arrive across multiple turns | Must-do / must-not-do / quality-improvement register, explicit confirmation workflow and boundary scenarios |
| **Adaptive decisions and traceability** | How to distinguish facts, assumptions, unknowns and conflicts, then route work by risk | Decision ledger and adaptive-routing PoCs |
| **Verifiable quality and maturity** | How to demonstrate engineering maturity instead of relying on docs or CI alone | Schemas, validators, scenario evaluations and L0–L5 model |
| **Real-host delivery boundaries** | How to separate canonical Skill capabilities from host-specific packaging | Codex / Claude Code adapter contract and initial package CLI |

## Standard workflow

Identify the input and choose only the steps required by task size, risk and available evidence. Not every Skill must implement every tool or cover every domain lifecycle stage.

<p align="center">
  <img src="assets/skill-factory-workflow.svg" width="85%" alt="Skill Factory workflow from intake and routing through asset review, project generation, Agent evaluation and continuous improvement">
</p>

**Implementation boundary:** The repository currently provides a factory task CLI, an initial asset resolver, decision-ledger and routing PoCs, schemas and validator tests. An initial deterministic project generator now creates a bounded candidate scaffold from a validated request or eligible factory task with optional ADR records. Model-assisted domain implementation and approved-asset composition remain in progress. A filesystem package/install CLI is available, but actual Codex / Claude Code discovery, invocation and L4 behavioral evidence remain unverified. The image describes the target standard workflow; it does not imply every stage is automated today.

## Typical use cases

- **Plan and scaffold a Skill:** Capture the goal, users, domain scope and constraints in a structured factory request, track the engineering task, and generate an initial bilingual project candidate for review.
- **Assess an existing Skill:** Review engineering completeness against lifecycle, architecture, asset and maturity contracts; identify evidence gaps.
- **Reuse existing engineering assets:** Check provenance, version, file digest, dependencies, host compatibility and license status. Unapproved candidates must not be reused in production.
- **Validate complex decisions:** Use the fact/assumption/unknown/conflict ledger and risk-routing PoCs to test clarification, escalation and blocking behavior.
- **Evaluate real Agent behavior:** Record host, model, Skill commit, raw outputs and decision/recovery evidence against versioned scenarios.

## Engineering deliverables and quality gates

A project is not complete merely because files have been generated. At minimum, it should make the following explicit:

- **Scope and inputs:** Goals, users, source materials, constraints, dependencies and non-goals.
- **Capability boundaries:** On every user turn, distinguish core responsibilities, prohibited work, in-scope quality improvements and unresolved scope changes; confirm new boundaries explicitly without repeatedly asking about unchanged decisions.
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
| Generate a Skill project candidate | [Project generator contract](standard/project-generator-contract.md) · `python scripts/generate_skill.py --request templates/factory-request.json --output ./generated/example-skill` |
| Run the baseline checks | `python -m pip install -r requirements-dev.txt`<br>`python scripts/validate_schemas.py`<br>`python -m pytest -q` |
| Understand asset reuse and rights | [Asset interface contract](standard/asset-contract.md) · [Asset resolution contract](standard/asset-resolution-contract.md) · [Asset registry](assets/registry.json) |
| Plan a software-development Skill | [Software development lifecycle profile](standard/software-development-profile.md) |
| Package a Skill for an Agent host | [Host adapter contract](standard/host-adapter-contract.md) · [Local installation guide](docs/local-installation.md) · `python scripts/package_skill.py --source ./generated/example-skill --host codex-cli --output ./dist/example-skill-codex` |
| Use the Skill Engineering Factory in Codex | [Factory Meta-Skill](factory-skill/SKILL.md) · [Real-host smoke test](evals/factory-skill-codex-smoke-test.md) · `python scripts/build_factory_skill.py --output ./dist/skill-engineering-factory` |
| Evaluate maturity and Agent behavior | [L0–L5 maturity model](rubrics/L0-L5-maturity-model.md) · [Evaluation standard](standard/evaluation.md) · [L4 evidence contract](standard/l4-evidence-contract.md) |
| Review implementation progress | [Implementation roadmap](plans/implementation-roadmap.md) · [Scenario evaluations](evals/scenarios/README.md) |
| Contribute | [Contribution guide](CONTRIBUTING.md) |

## Project status

The current priority is to close the engineering gap between standards, asset governance and deterministic validation on one side, and real-Agent behavioral evidence on the other. The repository remains under development and validation; it has not been declared production-ready. No merge process will begin before production-level gates are met and reviewed.

The normative core is host-neutral. Host-specific installation, packaging and runtime requirements belong in adapters or implementation documentation.

---

<sub>简体中文文档：[README.zh-CN.md](README.zh-CN.md) · Maturity claims are based on reviewable evidence.</sub>
