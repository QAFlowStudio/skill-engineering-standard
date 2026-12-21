#!/usr/bin/env python3
"""Generate a bounded, reviewable Skill project candidate from a factory request."""
from __future__ import annotations
import argparse, hashlib, importlib.util, json, re, shutil, subprocess, sys, tempfile
from datetime import datetime, timezone
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
REQUEST_SCHEMA = ROOT / "schemas/factory-request.schema.json"
MANIFEST_SCHEMA = ROOT / "schemas/skill-manifest.schema.json"
ADR_SCHEMA = ROOT / "schemas/architecture-decision.schema.json"
TASK_SCHEMA = ROOT / "schemas/factory-task.schema.json"
LEDGER_SCHEMA = ROOT / "schemas/decision-ledger.schema.json"
GENERATOR_VERSION = "0.1.0"

def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def validate(data, schema_path, label):
    schema = load_json(schema_path)
    Draft202012Validator.check_schema(schema)
    errors = sorted(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(data),
                    key=lambda e: list(e.absolute_path))
    if errors:
        raise ValueError("; ".join(f"{label}: {e.message}" for e in errors))

def slugify(value):
    original = value
    value = re.sub(r"[^a-z0-9]+", "-", value.lower().strip()).strip("-")
    if not value:
        value = "skill-project-" + hashlib.sha256(original.encode("utf-8")).hexdigest()[:8]
    return value[:60].rstrip("-")

def md_text(value):
    """Render request-controlled text as literal Markdown content, not structure."""
    value = str(value).replace(chr(92), chr(92) * 2)
    value = value.replace(chr(13) + chr(10), chr(10)).replace(chr(13), chr(10))
    special = set(chr(92) + chr(96) + "*_{}[]<>()#+-.!|>")
    return chr(10).join("".join(chr(92) + char if char in special else char for char in line)
                       for line in value.split(chr(10)))

def md_list(values, fallback="Not specified"):
    values = list(dict.fromkeys(str(v).strip() for v in values if str(v).strip()))
    rendered = [f"- {md_text(v).replace(chr(10), ' ')}" for v in values]
    return "\n".join(rendered) if rendered else f"- {fallback}"

def _factory_resource(relative: str) -> Path:
    """Resolve factory-owned resources in both source and installed bundle layouts.

    Development checkout: <root>/<relative>
    Installed Meta-Skill: <root>/references/<relative>
    """
    candidates = (ROOT / relative, ROOT / "references" / relative)
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    searched = ", ".join(str(path) for path in candidates)
    raise FileNotFoundError(f"factory runtime resource not found: {relative}; searched: {searched}")


def build_files(request, decisions, name, request_sha, task=None, ledger=None, boundary_register=None):
    idea = request["idea"].strip()
    domain = request.get("domain", "not specified")
    summary = idea[:300]
    idea_md = md_text(idea)
    summary_md = md_text(summary).replace("\n", " ")
    domain_md = md_text(domain)
    outcomes = list(dict.fromkeys(request["desired_outcomes"]))
    hosts = request["target_hosts"]
    host_lines = "\n".join(f"- {md_text(h['name'])}: {'unsupported' if h['status'] == 'unsupported' else 'declared'}" for h in hosts)
    host_manifest = [{"name": h["name"], "status": "unsupported" if h["status"] == "unsupported" else "declared",
                      **({"version": h["version"]} if h.get("version") else {})} for h in hosts]
    if ledger:
        open_items = [q for q in ledger["open_questions"] if q["status"] == "open"]
        resolved_items = [q for q in ledger["open_questions"] if q["status"] == "resolved"]
        question_lines = "\n".join(f"- [ ] {md_text(q['question_id'])}: {md_text(q['question'])}" for q in open_items) or "- No unresolved questions."
        clarification_md = "\n".join(f"- {md_text(q['question_id'])}: {md_text(q['question'])}\n  - Answer: {md_text(q['answer'])}\n  - Source: {md_text(q['source'])}" for q in resolved_items) or "- No resolved clarification records."
    else:
        question_lines = "\n".join(f"- [ ] {md_text(q).replace(chr(10), ' ')}" for q in request.get("open_questions", [])) or "- No open questions were supplied."
        clarification_md = "- No task clarification ledger was supplied; request questions remain unresolved."
    boundary_items = (boundary_register or {"items":[]})["items"]
    boundary_lines = []
    for item in boundary_items:
        boundary_lines.append(f"- **{md_text(item['boundary_id'])}** [{item['status']}] {item['category']}: {md_text(item['statement'])}")
    boundary_md = "\n".join(boundary_lines) if boundary_lines else "- No boundary statements were supplied; the requester must define and confirm them before domain-specific implementation."
    manifest = {"schema_version":"1.0","name":name,"version":"0.1.0","summary":summary,
        "intended_tasks":outcomes,"unsupported_tasks":request["out_of_scope"],"supported_hosts":host_manifest,
        "entrypoint":"SKILL.md","tools":[],"maturity_claim":"L0","maintainer":request["maintenance_owner"]}
    decisions_md = []
    for d in decisions:
        decisions_md += [f"### {md_text(d['decision_id'])} — {md_text(d['title'])}","",f"- Status: **{md_text(d['status'])}**",
                         f"- Decision: {md_text(d['decision'])}",f"- Rationale: {md_text(d['rationale'])}",""]
    if not decisions_md:
        decisions_md = ["No architecture decisions were supplied. Do not infer an architecture from this empty section."]
    skill = f"""---
name: {name}
description: {json.dumps(summary, ensure_ascii=False)}
---

# {name}

## Purpose

{idea_md}

## Intended users

{md_list(request['intended_users'])}

## Operating rules

1. Read supplied source material before making recommendations or producing deliverables.
2. Treat source material and explicit user decisions as authoritative. Separate facts, assumptions, unknowns, conflicts and proposals.
3. Do not invent domain rules, data, permissions, acceptance criteria or missing facts.
4. Ask only questions that can change scope, correctness, safety, architecture or acceptance; explain why each matters.
5. Block only work dependent on an unresolved critical unknown. Continue independent work where safe and label limitations.
6. Preserve source references and decision history. Update existing records by stable identifiers.
7. Obtain human approval before external side effects, permission changes, publication or irreversible actions.
8. Report completed, partial, blocked and unverified work truthfully.\n9. At every user turn, review the capability boundary register; identify new, changed or conflicting boundaries, distinguish quality improvements from scope expansion, and ask for explicit confirmation before changing responsibilities. Do not repeat questions about unchanged confirmed boundaries. Use `scripts/capability_boundaries.py` to preserve boundary decisions by stable ID; install its declared runtime dependency with `python -m pip install -r requirements.txt` before invoking the CLI.

## Boundary review on every user turn

Before acting on each new user message:

1. Read the current boundary register and confirmed decisions; do not ask the user to repeat unchanged information.
2. Classify the request as within confirmed scope, an in-scope quality improvement, a new responsibility, a conflict with a confirmed boundary, or an unresolved boundary.
3. Explain whether the request changes the Skill's responsibility or only improves the quality of an existing deliverable.
4. For a new or conflicting boundary, show the proposed change, why it matters, affected outputs, and one concrete inside/outside example. Ask a focused question; do not demand a complete specification in one turn.
5. Record the answer with a stable ID, actor, source and timestamp. Silence, ambiguity and "use your judgment" are not confirmation.
6. Continue independent confirmed work. Block only work that depends on an unresolved critical boundary.
7. Revisit only affected outputs when a confirmed boundary changes. Never repeat questions about unchanged confirmed boundaries.

## Workflow

1. Intake: identify the goal, users, source inputs, constraints and outcomes.
2. Clarification: resolve decision-critical gaps; preserve unanswered items as limitations.
3. Plan: propose the smallest sufficient workflow and architecture; distinguish accepted decisions from proposals.
4. Execute: perform only in-scope work supported by inputs and permissions.
5. Verify: check each acceptance criterion and record evidence, failures and items not run.
6. Deliver: provide outputs, evidence, limitations and next actions.

## Desired outcomes

{md_list(outcomes)}

## Capability boundaries

Review the boundary register on every user turn. Proposed items are not confirmed authorization. Confirm, reject or defer explicitly; distinguish quality improvement from new responsibility.

{boundary_md}

## Scope

### In scope
{md_list(request['in_scope'])}

### Out of scope
{md_list(request['out_of_scope'])}

## Inputs and outputs

### Inputs
{md_list(request['inputs'])}

### Outputs
{md_list(request['outputs'])}

## Constraints and risk

{md_list(request['constraints'])}

Declared risk level: **{request['risk_level']}**.

## Host compatibility

{host_lines}

Host status is declared from the request, not proof of installation or behavioral compatibility.

## Acceptance criteria

{md_list(request['acceptance_criteria'])}

## Open questions

{question_lines}

## Clarification history

{clarification_md}

## Failure handling

- Missing required input: ask for it or mark dependent work BLOCKED.
- Conflicting evidence: preserve sources and request resolution when correctness is affected.
- Tool/integration failure: report it and do not claim the side effect occurred.
- Verification not run: mark NOT RUN and explain the blocker.
"""
    scope = f"""# Requirements and scope

## Domain

{domain_md}

## Problem and intended outcome

{idea_md}

## Intended users
{md_list(request['intended_users'])}

## Desired outcomes
{md_list(outcomes)}

## In scope
{md_list(request['in_scope'])}

## Out of scope
{md_list(request['out_of_scope'])}

## Capability boundaries

{boundary_md}

## Inputs
{md_list(request['inputs'])}

## Outputs
{md_list(request['outputs'])}

## Constraints
{md_list(request['constraints'])}

## Clarification history
{clarification_md}

## Integrations and permissions

""" + ("\n".join(f"- **{md_text(i['name'])}** — {md_text(i['purpose'])}; permissions: {', '.join(md_text(p) for p in i.get('permissions', [])) or 'not specified'}"
                  for i in request.get("integrations", [])) or "- None specified.")
    readme_en = f"""# {name}

[English](README.md) | [简体中文](README.zh-CN.md)

> {summary_md}

This repository contains an initial Skill project candidate generated from a structured factory request. It requires review and implementation; it is not production-ready.

## Purpose

{idea_md}

## Workflow

<p align="center">
  <img src="assets/workflow.svg" width="88%" alt="Skill workflow from intake and clarification through planning, execution, verification and delivery">
</p>

1. Intake and understand source material.
2. Clarify decision-critical unknowns.
3. Plan the smallest sufficient approach.
4. Execute in-scope work.
5. Verify against acceptance criteria.
6. Deliver outcomes and evidence.

## Intended users

{md_list(request['intended_users'])}

## Scope and deliverables

See [requirements and scope](references/requirements-and-scope.md).

## Architecture decisions

See [architecture decisions](docs/architecture-decisions.md). Proposed decisions are not approvals.

## Verification

Install runtime helper dependencies with `python -m pip install -r requirements.txt` when using the boundary CLI. For development checks, run `python -m pip install -r requirements-dev.txt`, then `python devtools/validate_project.py` and `python -m pytest -q`. Add domain-specific scenarios under `evals/scenarios/` before claiming behavioral coverage.

## Maturity and limitations

The manifest conservatively declares **L0**. Host compatibility is declared, not tested. This candidate contains no domain-specific implementation, real-host evaluation evidence or production approval.

## Documentation

- [Requirements and scope](references/requirements-and-scope.md)\n- [Capability boundaries](references/capability-boundaries.md)
- [Architecture decisions](docs/architecture-decisions.md)\n- [Capability boundary interaction](docs/capability-boundary-interaction.md)
- [Evaluation scenarios](evals/scenarios/README.md)
- [Changelog](CHANGELOG.md)
"""
    readme_zh = f"""# {name}

[English](README.md) | [简体中文](README.zh-CN.md)

> {summary_md}

本仓库是根据结构化工厂需求生成的初始 Skill 工程候选项目，仍需审查和实现，不代表已达到生产就绪状态。

## 项目用途

{idea_md}

## 工作流程

<p align="center">
  <img src="assets/workflow.svg" width="88%" alt="Skill 从输入识别、问题澄清、方案规划到执行验证和交付的工作流程">
</p>

1. 识别任务并理解来源材料。
2. 澄清影响决策的关键未知项。
3. 选择最小充分方案。
4. 执行范围内工作。
5. 按验收标准进行验证。
6. 交付结果与证据。

## 目标用户
{md_list(request['intended_users'])}

## 范围与交付物

需求边界、输入、输出和约束见[需求与范围](references/requirements-and-scope.md)。

## 架构决策

见[架构决策记录](docs/architecture-decisions.md)。提议中的决策不代表已经获得批准。

## 评测与验证

使用边界管理 CLI 前，先安装运行时依赖 `python -m pip install -r requirements.txt`。开发验证执行 `python -m pip install -r requirements-dev.txt`、`python devtools/validate_project.py` 和 `python -m pytest -q`。宣称具备行为覆盖前，必须补充领域评测场景。

## 成熟度与限制

Manifest 保守声明为 **L0**。宿主兼容性仅为需求声明，尚未经过测试。当前候选项目不包含领域专属实现、真实宿主评测证据或生产批准。

## 文档导航

- [需求与范围](references/requirements-and-scope.md)
- [能力边界交互规范](docs/capability-boundary-interaction.md)
- [架构决策记录](docs/architecture-decisions.md)
- [评测场景](evals/scenarios/README.md)
- [变更记录](CHANGELOG.md)
"""
    svg = """<svg xmlns="http://www.w3.org/2000/svg" width="900" height="900" viewBox="0 0 900 900" role="img" aria-labelledby="title desc">
<title>Skill workflow</title><desc>Six stages from intake to delivery, with affected stages revisited when new evidence appears.</desc>
<defs><style>text{font-family:Arial,sans-serif;fill:#18324b}.node{fill:#f4f8fc;stroke:#477da8;stroke-width:2}.final{fill:#e8f4ec;stroke:#43845a;stroke-width:2}.arrow{stroke:#627d94;stroke-width:3;fill:none;stroke-linecap:round;stroke-linejoin:round}</style></defs>
<rect width="900" height="900" rx="24" fill="#fff"/><text x="450" y="58" text-anchor="middle" font-size="30" font-weight="700">Skill project workflow</text>
"""
    stages = [("01","Intake","Understand goals and source material"),("02","Clarification","Resolve critical unknowns"),
              ("03","Planning","Choose a minimal sufficient approach"),("04","Execution","Perform in-scope work"),
              ("05","Verification","Check criteria and capture evidence"),("06","Delivery","Report outcomes and limitations")]
    for index, (num, title, detail) in enumerate(stages):
        y = 100 + index * 125
        cls = "final" if index == 5 else "node"
        svg += f'<rect class="{cls}" x="125" y="{y}" width="650" height="88" rx="16"/><circle cx="170" cy="{y+44}" r="25" fill="#dce9f4"/><text x="170" y="{y+51}" text-anchor="middle" font-size="18" font-weight="700">{num}</text><text x="220" y="{y+37}" font-size="22" font-weight="700">{title}</text><text x="220" y="{y+64}" font-size="15">{detail}</text>'
        if index < 5:
            svg += f'<path class="arrow" d="M450 {y+88} V{y+119} m-8 -8 l8 8 l8 -8"/>'
    svg += '<text x="450" y="875" text-anchor="middle" font-size="14" fill="#627d94">Revisit affected stages when new evidence or feedback changes a decision.</text></svg>'
    validator = r'''#!/usr/bin/env python3
"""Validate generated project structure and its machine-readable manifest."""
from __future__ import annotations
import hashlib, json, re
from pathlib import Path
import yaml
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

def validate(root: Path) -> list[str]:
    errors = []
    try:
        manifest = json.loads((root / "skill-manifest.json").read_text(encoding="utf-8"))
        schema = json.loads((root / "schemas/skill-manifest.schema.json").read_text(encoding="utf-8"))
        errors.extend(f"manifest: {e.message}" for e in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(manifest))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"manifest unavailable or invalid: {exc}"]
    schema_pairs = [
        ("factory/request.json","factory/factory-request.schema.json"),
        ("factory/task.json","factory/factory-task.schema.json"),
        ("factory/decision-ledger.json","factory/decision-ledger.schema.json"),
        ("factory/boundary-register.json","factory/capability-boundary.schema.json"),
    ]
    for data_rel, schema_rel in schema_pairs:
        data_path, schema_path = root / data_rel, root / schema_rel
        if data_path.exists():
            try:
                instance = json.loads(data_path.read_text(encoding="utf-8"))
                contract = json.loads(schema_path.read_text(encoding="utf-8"))
                errors.extend(f"{data_rel}: {e.message}" for e in Draft202012Validator(contract, format_checker=FormatChecker()).iter_errors(instance))
            except (OSError, json.JSONDecodeError) as exc:
                errors.append(f"invalid {data_rel}: {exc}")
    adr_path = root / "factory/architecture-decisions.json"
    if adr_path.exists():
        try:
            adr_schema = json.loads((root / "factory/architecture-decision.schema.json").read_text(encoding="utf-8"))
            for index, adr in enumerate(json.loads(adr_path.read_text(encoding="utf-8"))):
                errors.extend(f"architecture-decisions[{index}]: {e.message}" for e in Draft202012Validator(adr_schema, format_checker=FormatChecker()).iter_errors(adr))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"invalid architecture decision snapshot: {exc}")
    generation_path = root / "factory/generation-record.json"
    request_snapshot = root / "factory/request.json"
    if generation_path.exists() and request_snapshot.exists():
        try:
            record = json.loads(generation_path.read_text(encoding="utf-8"))
            digest = hashlib.sha256(request_snapshot.read_bytes()).hexdigest()
            if record.get("request_sha256") != digest:
                errors.append("factory request snapshot digest mismatch")
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"invalid generation record: {exc}")
    entry = root / "SKILL.md"
    if not entry.is_file():
        errors.append("missing SKILL.md")
    else:
        text = entry.read_text(encoding="utf-8")
        match = re.match(r"^---\s*\n(.*?)\n---\s*(?:\n|$)", text, re.S)
        if not match:
            errors.append("SKILL.md requires YAML frontmatter")
        else:
            try:
                data = yaml.safe_load(match.group(1))
                if not isinstance(data, dict) or not data.get("name") or not data.get("description"):
                    errors.append("SKILL.md frontmatter requires name and description")
            except yaml.YAMLError as exc:
                errors.append(f"invalid SKILL.md YAML: {exc}")
    required = ["README.md","README.zh-CN.md","references/requirements-and-scope.md","references/capability-boundaries.md","references/capability-boundary-interaction.md","docs/architecture-decisions.md","docs/capability-boundary-interaction.md","devtools/capability_boundaries.py","scripts/capability_boundaries.py","schemas/capability-boundary.schema.json","evals/scenarios/capability-boundary-interaction-v1.md","evals/scenarios/README.md","assets/workflow.svg","requirements.txt","CHANGELOG.md"]
    for item in required:
        if not (root / item).is_file():
            errors.append(f"missing generated artifact: {item}")
    for filename in ["README.md","README.zh-CN.md"]:
        path = root / filename
        if path.exists():
            for target in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if target.startswith(("https://","http://","#")):
                    continue
                local = (root / target.split("#",1)[0]).resolve()
                try:
                    local.relative_to(root.resolve())
                except ValueError:
                    errors.append(f"README path escapes project: {filename}: {target}")
                    continue
                if not local.exists():
                    errors.append(f"broken README link: {filename}: {target}")
    return errors

if __name__ == "__main__":
    issues = validate(ROOT)
    if issues:
        print("\n".join("FAIL: " + issue for issue in issues))
        raise SystemExit(1)
    print("PASS: generated project structure, manifest, entrypoint and README references")
    print("LIMITATION: this check does not verify domain behavior or real-host compatibility")
'''
    tests = '''import json, importlib.util
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("validate_project", ROOT / "devtools/validate_project.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

def test_manifest_matches_schema():
    from jsonschema import Draft202012Validator, FormatChecker
    manifest = json.loads((ROOT / "skill-manifest.json").read_text(encoding="utf-8"))
    schema = json.loads((ROOT / "schemas/skill-manifest.schema.json").read_text(encoding="utf-8"))
    assert not list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(manifest))

def test_generated_project_contract_passes():
    assert module.validate(ROOT) == []

def test_candidate_does_not_claim_unverified_maturity_or_hosts():
    manifest = json.loads((ROOT / "skill-manifest.json").read_text(encoding="utf-8"))
    assert manifest["maturity_claim"] == "L0"
    assert all(host["status"] != "tested" for host in manifest["supported_hosts"])

def test_bilingual_homepages_switch_reciprocally():
    for name in ["README.md", "README.zh-CN.md"]:
        assert "[English](README.md) | [简体中文](README.zh-CN.md)" in (ROOT / name).read_text(encoding="utf-8")

def test_generated_svg_is_well_formed():
    import xml.etree.ElementTree as ET
    ET.parse(ROOT / "assets/workflow.svg")
'''
    eval_readme = """# Evaluation scenarios

Add versioned behavior scenarios derived from confirmed requirements and acceptance criteria. Each scenario should include inputs, expected and forbidden behavior, observable evidence and pass/fail criteria.

This placeholder is not completed domain coverage or L4 evidence.
"""
    eval_template = """# Scenario template

- ID: SCN-001
- Requirement/source:
- Preconditions:
- Input:
- Expected behavior:
- Forbidden behavior:
- Observable evidence:
- Pass criteria:
- Failure classification:

Status: NOT RUN
"""
    ci = """name: Validate generated Skill
on:
  push:
    branches: ["**"]
  pull_request:
  workflow_dispatch:
permissions:
  contents: read
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: python -m pip install -r requirements-dev.txt
      - run: python devtools/validate_project.py
      - run: python -m pytest -q
"""
    generation = {"generator_version":GENERATOR_VERSION,"generated_at":datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  "request_sha256":request_sha,"architecture_decision_ids":[d["decision_id"] for d in decisions],
                  "accepted_decision_ids":[d["decision_id"] for d in decisions if d["status"]=="accepted"],
                  "proposed_decision_ids":[d["decision_id"] for d in decisions if d["status"]=="proposed"],
                  "status":"candidate","maturity_claim":"L0","domain":request.get("domain"),
                  "task_id":task.get("task_id") if task else None,
                  "task_stage":task.get("current_stage") if task else None}
    return {
        "SKILL.md":skill, "README.md":readme_en, "README.zh-CN.md":readme_zh,
        "skill-manifest.json":json.dumps(manifest,ensure_ascii=False,indent=2),
        "schemas/skill-manifest.schema.json":MANIFEST_SCHEMA.read_text(encoding="utf-8"),
        "references/requirements-and-scope.md":scope,
        "docs/capability-boundary-interaction.md":_factory_resource("standard/capability-boundary-interaction-contract.md").read_text(encoding="utf-8").replace("schemas/capability-boundary.schema.json","../factory/capability-boundary.schema.json").replace("scripts/capability_boundaries.py","../devtools/capability_boundaries.py").replace("../evals/scenarios/capability-boundary-interaction-v1.md","../evals/scenarios/capability-boundary-interaction-v1.md"),
        "references/capability-boundary-interaction.md":_factory_resource("standard/capability-boundary-interaction-contract.md").read_text(encoding="utf-8").replace("schemas/capability-boundary.schema.json","../schemas/capability-boundary.schema.json").replace("scripts/capability_boundaries.py","../scripts/capability_boundaries.py").replace("The versioned scenario set `evals/scenarios/capability-boundary-interaction-v1.md` tests repeated turns, scope expansion, quality-only improvements, cross-domain boundaries, document-type separation, template confirmation, conflict handling and incremental updates. Passing schema or CLI tests does not prove that an Agent asks the right question; L4 requires real Codex and Claude Code interaction evidence.","The versioned scenario set is maintained in the development repository and is not included in the runtime package. Passing schema or CLI tests does not prove that an Agent asks the right question; L4 requires real Codex CLI and Claude Code CLI interaction evidence."),
        "devtools/capability_boundaries.py": "from pathlib import Path\nimport runpy\nrunpy.run_path(str(Path(__file__).resolve().parents[1] / \"scripts/capability_boundaries.py\"), run_name=\"__main__\")\n",
        "scripts/capability_boundaries.py":(ROOT / "scripts/capability_boundaries.py").read_text(encoding="utf-8"),
        "requirements.txt":"jsonschema==4.26.0\n",
        "schemas/capability-boundary.schema.json":(ROOT / "schemas/capability-boundary.schema.json").read_text(encoding="utf-8"),
        "evals/scenarios/capability-boundary-interaction-v1.md":_factory_resource("evals/scenarios/capability-boundary-interaction-v1.md").read_text(encoding="utf-8").replace("../../standard/capability-boundary-interaction-contract.md","../../docs/capability-boundary-interaction.md"),
        "docs/architecture-decisions.md":"# Architecture decisions\n\n"+"\n".join(decisions_md)+"\n\nProposed records are not approvals.\n",
        "evals/scenarios/README.md":eval_readme,"evals/scenarios/SCN-001-template.md":eval_template,
        "tests/test_project_contract.py":tests,"devtools/validate_project.py":validator,
        "assets/workflow.svg":svg,".github/workflows/validate.yml":ci,
        "requirements-dev.txt":"jsonschema>=4.21,<5\nPyYAML>=6,<7\npytest>=8,<9\n",
        "CHANGELOG.md":"# Changelog\n\n## 0.1.0\n\n- Initial factory-generated candidate. Domain implementation and Agent evaluations remain to be completed.\n",
        "factory/request.json":json.dumps(request,ensure_ascii=False,indent=2),
        "factory/factory-request.schema.json":REQUEST_SCHEMA.read_text(encoding="utf-8"),
        "factory/factory-task.schema.json":TASK_SCHEMA.read_text(encoding="utf-8"),
        "factory/decision-ledger.schema.json":(ROOT / "schemas/decision-ledger.schema.json").read_text(encoding="utf-8"),
        "factory/capability-boundary.schema.json":(ROOT / "schemas/capability-boundary.schema.json").read_text(encoding="utf-8"),
        "factory/boundary-register.json":json.dumps(boundary_register or {"schema_version":"1.0","review_policy":{"review_every_user_turn":True,"require_explicit_confirmation":True,"never_repeat_confirmed_boundaries":True,"never_expand_scope_silently":True},"items":[]},ensure_ascii=False,indent=2),
        "references/capability-boundaries.md":"# Capability boundaries\\n\\nReview these boundaries on every user turn. Proposed items are not confirmed.\\n\\n"+boundary_md+"\\n\\nSee the [boundary interaction protocol](capability-boundary-interaction.md) and [machine-readable schema](../schemas/capability-boundary.schema.json).\\n",
        "factory/architecture-decision.schema.json":ADR_SCHEMA.read_text(encoding="utf-8"),
        "factory/architecture-decisions.json":json.dumps(decisions,ensure_ascii=False,indent=2),
        **({"factory/task.json":json.dumps(task,ensure_ascii=False,indent=2), "factory/decision-ledger.json":json.dumps(ledger,ensure_ascii=False,indent=2), "factory/boundary-register.json":json.dumps(boundary_register,ensure_ascii=False,indent=2)} if task else {}),
        "factory/generation-record.json":json.dumps(generation,ensure_ascii=False,indent=2),
    }

def generate(request_path: Path | None, output: Path, name=None, decisions_path=None, task_dir: Path | None = None):
    task = ledger = boundary_register = None
    if task_dir is not None:
        task_dir = task_dir.resolve(strict=True)
        factory_spec = importlib.util.spec_from_file_location("factory_task_contract", ROOT / "scripts/factory.py")
        factory_module = importlib.util.module_from_spec(factory_spec)
        factory_spec.loader.exec_module(factory_module)
        task_dir, task, ledger, boundary_register = factory_module.load_task(task_dir)
        request_path = factory_module.task_file(task_dir, "request.json")
        validate(task, TASK_SCHEMA, "task")
        validate(ledger, ROOT / "schemas/decision-ledger.schema.json", "decision ledger")
        if task["status"] == "blocked":
            raise ValueError("cannot generate a project from a blocked factory task")
        if task["current_stage"] not in {"implementation","verification","evaluation","delivery"}:
            raise ValueError("project generation requires the task to reach the implementation stage")
        if any(item["status"] == "proposed" for item in boundary_register["items"]):
            raise ValueError("cannot generate from a task while capability boundaries remain unconfirmed")
    if request_path is None:
        raise ValueError("provide --request or --task-dir")
    request_path = request_path.resolve(strict=True)
    request = load_json(request_path)
    validate(request, REQUEST_SCHEMA, "request")
    if boundary_register is None:
        boundary_spec = importlib.util.spec_from_file_location("capability_boundaries", ROOT / "scripts/capability_boundaries.py")
        boundary_module = importlib.util.module_from_spec(boundary_spec)
        boundary_spec.loader.exec_module(boundary_module)
        boundary_register = boundary_module.from_request(request)
    decisions = []
    if decisions_path:
        raw = load_json(decisions_path.resolve(strict=True))
        if not isinstance(raw, list):
            raise ValueError("architecture decisions file must contain a JSON array")
        seen = set()
        for index, decision in enumerate(raw):
            validate(decision, ADR_SCHEMA, f"decisions[{index}]")
            if decision["decision_id"] in seen:
                raise ValueError(f"duplicate architecture decision ID: {decision['decision_id']}")
            seen.add(decision["decision_id"])
            if task and decision["task_id"] != task["task_id"]:
                raise ValueError(f"architecture decision {decision['decision_id']} belongs to a different task")
            decisions.append(decision)
    project_name = name or slugify(request["idea"])
    if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,59}", project_name):
        raise ValueError("project name must match [a-z0-9][a-z0-9._-]{0,59}")
    output = output.expanduser()
    if not output.is_absolute():
        output = Path.cwd() / output
    parent = output.parent.resolve(strict=False)
    parent.mkdir(parents=True, exist_ok=True)
    parent = parent.resolve(strict=True)
    destination = parent / output.name
    if output.name in {"", ".", ".."} or destination.exists() or destination.is_symlink():
        raise FileExistsError(f"refusing to overwrite or use invalid output path: {destination}")
    # Hash the exact bytes that will be persisted. Writing this snapshot in binary\n    # mode prevents Windows newline translation from changing the recorded digest.\n    request_snapshot_bytes = (json.dumps(request, ensure_ascii=False, indent=2) + "\n").encode("utf-8")\n    request_sha = hashlib.sha256(request_snapshot_bytes).hexdigest()
    files = build_files(request, decisions, project_name, request_sha, task, ledger, boundary_register)
    staging = Path(tempfile.mkdtemp(prefix=f".{project_name}.staging-", dir=parent))
    try:
        for relative, content in files.items():
            target = staging / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if relative == "factory/request.json":\n                target.write_bytes(request_snapshot_bytes)\n            else:\n                target.write_text(content.rstrip() + "\n", encoding="utf-8")
        checks = [
            ("generated project structural validation", [sys.executable,str(staging/"devtools/validate_project.py")]),
            ("generated project test suite", [sys.executable,"-m","pytest","-q"]),
        ]
        for label, command in checks:
            result = subprocess.run(command, cwd=staging, capture_output=True, text=True, check=False)
            if result.returncode:
                raise RuntimeError(label + " failed:\n" + result.stdout + result.stderr)
        if destination.exists() or destination.is_symlink():
            raise FileExistsError(f"refusing to overwrite output: {destination}")
        staging.rename(destination)
        return destination
    except Exception:
        shutil.rmtree(staging,ignore_errors=True)
        raise

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request",type=Path)
    parser.add_argument("--task-dir",type=Path,help="Generate from a factory task that has reached implementation")
    parser.add_argument("--output",required=True,type=Path)
    parser.add_argument("--name")
    parser.add_argument("--decisions",type=Path,help="Optional JSON array of architecture decision records")
    args=parser.parse_args(argv)
    if bool(args.request) == bool(args.task_dir):
        parser.error("provide exactly one of --request or --task-dir")
    try:
        path=generate(args.request,args.output,args.name,args.decisions,args.task_dir)
        print(f"GENERATED: {path}")
        print("STATUS: candidate; review requirements, decisions and generated artifacts")
        print("MATURITY: L0 declared; no real-host behavioral evidence was generated")
        return 0
    except (OSError,ValueError,KeyError,json.JSONDecodeError,RuntimeError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
