# Skill Engineering Standard

[English](README.md) | [简体中文](README.zh-CN.md)

**A versioned, evidence-driven engineering standard and factory for AI Agent Skills.**

This repository defines how to turn an idea or source materials into a maintainable, testable, host-aware Skill engineering project—not merely a prompt file. It supports any domain, with a priority software-development profile spanning requirements, architecture, frontend/backend implementation, testing, release, deployment and maintenance.

> **Status:** Standard development and validation in progress  
> **Target:** Production-ready v1.0

## What this standard covers

- **Idea-to-project Skill Factory:** iterative clarification, task tracking and complete project delivery.
- **Versioned asset registry:** explicit interfaces, dependencies, provenance, rights and compatibility gates, including a reusable project-homepage README design system.
- **Architecture boundaries:** separate instructions, references, deterministic tools, model reasoning and external integrations.
- **L0–L5 maturity model:** cumulative levels with mandatory gates and evidence requirements.
- **Engineering contracts:** machine-readable manifests, schemas, validation, scenario-based Agent evaluation and release governance.
- **Host adapters:** keep canonical Skill capabilities separate from Codex- and Claude Code-specific packaging.

## Core principle

Maturity is determined by demonstrated capability and evidence—not by directory structure, code volume, README claims or CI badges. Automated checks prove only the properties they test; they do not prove that an Agent reliably uses a Skill.

## Quick start

1. **Understand the standard:** start with the [lifecycle](standard/lifecycle.md), [architecture standard](standard/architecture.md) and [Skill Factory standard](standard/factory.md).
2. **Describe the idea:** use the [factory request template](templates/factory-request.json).
3. **Review reusable assets:** review the [asset registry](assets/registry.json), [asset interface contract](standard/asset-contract.md), [approved asset resolution contract](standard/asset-resolution-contract.md), [project homepage README contract](standard/project-homepage-readme-contract.md) and [software development lifecycle profile](standard/software-development-profile.md). Registry candidates are not approved for production reuse.
4. **Create a tracked task:** follow the [factory task lifecycle](standard/factory-task-lifecycle.md):
   `python scripts/factory.py create-task --request <request.json> --workspace .`
5. **Define the Skill project:** start from the [skill manifest template](templates/skill-manifest.json) and [asset manifest template](templates/asset-manifest.json). See the [Codex/Claude Code adapter contract](standard/host-adapter-contract.md) for host packaging boundaries.
6. **Set the target maturity:** use the [L0–L5 rubric](rubrics/L0-L5-maturity-model.md).
7. **Run engineering checks:** install development dependencies and run:
   ```bash
   python -m pip install -r requirements-dev.txt
   python scripts/validate_schemas.py
   python -m pytest -q
   ```
8. **Evaluate real Agent behavior:** use versioned scenarios and record the host, model, Skill commit, scenario set, raw output and evidence with the [evaluation result template](templates/evaluation-result.json). For L4 readiness, follow the [real-Agent evidence contract](standard/l4-evidence-contract.md). Structural validation is not L4 certification.

## Implementation roadmap

Track factory delivery through the [sequenced implementation backlog](plans/implementation-roadmap.md). The task CLI creates execution records; the roadmap tracks repository-level milestones.

## Maturity levels

| Level | Meaning |
|---|---|
| **L0 — Prompt** | Role and instructions |
| **L1 — Workflow** | Explicit process and input/output contract |
| **L2 — Professional** | Domain knowledge and reusable methods |
| **L3 — Engineered** | Tools, automation and independent checks |
| **L4 — Intelligent** | Demonstrated Agent decisions and recovery |
| **L5 — Production** | Continuous evaluation, monitoring and feedback loop |

Levels are cumulative. Mandatory gates apply before any scoring or qualitative summary. Missing evidence is not a pass.

## Repository map

| Path | Purpose |
|---|---|
| `standard/` | Normative lifecycle, architecture, factory, asset, README homepage, software development, host adapter, evaluation and governance contracts. |
| `rubrics/` | L0–L5 maturity model. |
| `schemas/` | JSON Schemas for requests, assets, manifests and evaluation records. |
| `templates/` | Factory request, project skeleton, asset/Skill manifests, evaluation and review templates. |
| `assets/` | Reference inventory and reusable engineering asset registry, including README homepage patterns. |
| `evals/` | Scenario evaluation guidance. |
| `plans/` | Sequenced Skill Factory implementation backlog. |
| `scripts/` | Deterministic validation and factory task tools. |
| `tests/` | Tests for the standard and validators. |

## Development status and governance

The standard is not yet declared production-ready. Development and validation work is being performed on a feature branch; no pull request or merge is initiated until production-readiness criteria have been met and reviewed.

A maturity claim must identify the evaluated commit, Skill version, host/model context, scenario set, raw outcomes and supporting evidence. See [evaluation requirements](standard/evaluation.md) and [contribution rules](CONTRIBUTING.md).

The normative core is host-neutral. Host-specific packaging and installation guidance belongs in adapters or implementation documentation, not in the core standard.
