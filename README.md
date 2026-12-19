# Skill Engineering Standard

**A versioned, evidence-driven engineering standard for AI agent skills.**

This repository defines how to design, implement, evaluate, release, and maintain reusable AI agent skills for use across agent hosts.

> **Status:** Standard development and validation in progress · **Target:** production-ready v1.0

## What this standard covers

- Skill lifecycle from problem qualification through maintenance.\n- A reusable Skill Factory pipeline for generating L3 engineering candidates from business ideas.
- Architecture boundaries for instructions, references, deterministic tools, model reasoning, and external integrations.
- L0–L5 maturity classification with mandatory gates and evidence requirements.
- Machine-readable manifests and evaluation records.
- Static validation, schema tests, scenario-based agent evaluation, and release governance.

## Core principle

Maturity is determined by demonstrated capability and evidence—not by directory structure, code volume, README claims, or CI badges. Automated checks prove only the properties they test; they do not prove that an agent reliably uses a skill.

## Quick start

1. Read [the lifecycle](standard/lifecycle.md), [architecture standard](standard/architecture.md), and [Skill Factory standard](standard/factory.md).\n2. Describe the idea using [the factory request template](templates/factory-request.json), then consult the [reusable asset catalog](assets/README.md).
3. Start from [the skill manifest template](templates/skill-manifest.json).
4. Select the intended maturity level using [the L0–L5 rubric](rubrics/L0-L5-maturity-model.md).
5. Install development dependencies and run checks:

   ```bash
   python -m pip install -r requirements-dev.txt
   python scripts/validate_schemas.py
   python -m pytest -q
   ```

6. Evaluate actual agent behavior using versioned scenarios. Record host, model, skill commit, scenario set, raw output, and evidence using [the evaluation result template](templates/evaluation-result.json).

## Maturity levels

| Level | Meaning |
|---|---|
| L0 | Prompt: role and instructions |
| L1 | Workflow: explicit process and I/O contract |
| L2 | Professional: domain knowledge and reusable methods |
| L3 | Engineered: tools, automation, and independent checks |
| L4 | Intelligent: demonstrated agent decisions and recovery |
| L5 | Production: continuous evaluation, monitoring, and feedback loop |

Levels are cumulative. Mandatory gates apply before any scoring or qualitative summary. Missing evidence is not a pass.

## Repository map

| Path | Purpose |
|---|---|
| `standard/` | Normative lifecycle, architecture, evaluation, governance |
| `rubrics/` | L0–L5 maturity model |
| `schemas/` | JSON Schemas |
| `templates/` | Factory request, project skeleton, manifest, evaluation, review, and scenario templates |\n| `assets/` | Reusable engineering asset catalog and extraction backlog |
| `evals/` | Scenario evaluation guidance |
| `scripts/` | Deterministic validation tools |
| `tests/` | Tests for the standard and validators |

## Development status and governance

The standard is not yet declared production-ready. Development and validation work is being performed on a feature branch; no pull request or merge is initiated until the production-readiness criteria have been met and reviewed.

A maturity claim must identify the evaluated commit, skill version, host/model context, scenario set, raw outcomes, and supporting evidence. See [evaluation requirements](standard/evaluation.md) and [contribution rules](CONTRIBUTING.md).

The normative core is host-neutral. Host-specific packaging and installation guidance belongs in adapters or implementation documentation, not in the core standard.
