# Skill Engineering Standard | Skill 工程标准

**A versioned, evidence-driven engineering standard and factory for AI Agent Skills.**  
**面向 AI Agent Skill 的版本化、证据驱动工程标准与生产工厂。**

This repository defines how to turn an idea or source materials into a maintainable, testable, host-aware Skill engineering project—not merely a prompt file. It supports any domain, with a priority software-development profile spanning requirements, architecture, frontend/backend implementation, testing, release, deployment and maintenance.

本仓库定义如何将一个想法或一组原始资料，转化为可维护、可测试、适配不同宿主的完整 Skill 工程项目，而不只是生成一个 Prompt 或 SKILL.md。标准适用于所有专业领域，并重点增强软件开发领域，覆盖需求、架构、前后端实现、测试、发布、部署与维护。

> **Status / 状态:** Standard development and validation in progress / 标准开发与验证进行中  
> **Target / 目标:** Production-ready v1.0 / 达到可生产使用的 v1.0

## What this standard covers | 本标准涵盖的内容

- **Idea-to-project Skill Factory / 从想法到项目的 Skill 工厂：** iterative clarification, task tracking and complete project delivery. / 支持持续澄清、任务跟踪和完整项目交付。
- **Versioned asset registry / 版本化资产注册表：** explicit interfaces, dependencies, provenance, rights and compatibility gates, including a reusable project-homepage README design system. / 明确资产接口、依赖、来源、权利与兼容性门禁，并沉淀可复用的项目首页 README 设计体系。
- **Architecture boundaries / 架构边界：** separate instructions, references, deterministic tools, model reasoning and external integrations. / 区分指令、参考资料、确定性工具、模型推理与外部集成。
- **L0–L5 maturity model / L0–L5 成熟度模型：** cumulative levels with mandatory gates and evidence requirements. / 定义逐级累积的成熟度等级、准入门禁和证据要求。
- **Engineering contracts / 工程契约：** machine-readable manifests, schemas, validation, scenario-based Agent evaluation and release governance. / 提供机器可读 Manifest、Schema、校验、场景化 Agent 评测与发布治理。
- **Host adapters / 宿主适配器：** keep canonical Skill capabilities separate from Codex- and Claude Code-specific packaging. / 将 Skill 核心能力与 Codex、Claude Code 等宿主的打包方式分离。

## Core principle | 核心原则

Maturity is determined by demonstrated capability and evidence—not by directory structure, code volume, README claims or CI badges. Automated checks prove only the properties they test; they do not prove that an Agent reliably uses a Skill.

成熟度由真实能力和可核验证据决定，而不是由目录结构、代码数量、README 描述或 CI 徽章决定。自动化检查只能证明其实际覆盖的检查项，不能代替真实 Agent 使用 Skill 的行为验证。

## Quick start | 快速开始

1. **Understand the standard / 阅读标准：** start with the [lifecycle](standard/lifecycle.md), [architecture standard](standard/architecture.md) and [Skill Factory standard](standard/factory.md).  
   从[生命周期规范](standard/lifecycle.md)、[架构规范](standard/architecture.md)和 [Skill 工厂规范](standard/factory.md)开始。

2. **Describe the idea / 描述需求：** use the [factory request template](templates/factory-request.json).  
   使用[工厂需求模板](templates/factory-request.json)描述想法、目标和约束。

3. **Review reusable assets / 检查可复用资产：** review the [asset registry](assets/registry.json), [asset interface contract](standard/asset-contract.md), [approved asset resolution contract](standard/asset-resolution-contract.md), [project homepage README contract](standard/project-homepage-readme-contract.md) and [software development lifecycle profile](standard/software-development-profile.md). Registry candidates are not approved for production reuse.  
   查看[资产注册表](assets/registry.json)、[资产接口契约](standard/asset-contract.md)、[已批准资产解析契约](standard/asset-resolution-contract.md)、[项目首页 README 规范](standard/project-homepage-readme-contract.md)和[软件开发全生命周期能力规范](standard/software-development-profile.md)。注册表中的候选资产不代表已获准用于生产项目。

4. **Create a tracked task / 创建可跟踪任务：** follow the [factory task lifecycle](standard/factory-task-lifecycle.md):  
   按照[工厂任务生命周期](standard/factory-task-lifecycle.md)创建任务：
   `python scripts/factory.py create-task --request <request.json> --workspace .`

5. **Define the Skill project / 定义 Skill 项目：** start from the [skill manifest template](templates/skill-manifest.json) and [asset manifest template](templates/asset-manifest.json). See the [Codex/Claude Code adapter contract](standard/host-adapter-contract.md) for host packaging boundaries.  
   从 [Skill Manifest 模板](templates/skill-manifest.json)和[资产 Manifest 模板](templates/asset-manifest.json)开始；宿主打包边界请参考 [Codex/Claude Code 适配契约](standard/host-adapter-contract.md)。

6. **Set the target maturity / 明确目标等级：** use the [L0–L5 rubric](rubrics/L0-L5-maturity-model.md).  
   使用 [L0–L5 成熟度标准](rubrics/L0-L5-maturity-model.md)确定目标等级和准入要求。

7. **Run engineering checks / 执行工程检查：** install development dependencies and run:  
   安装开发依赖并执行以下命令：

   ```bash
   python -m pip install -r requirements-dev.txt
   python scripts/validate_schemas.py
   python -m pytest -q
   ```

8. **Evaluate real Agent behavior / 验证真实 Agent 行为：** use versioned scenarios and record the host, model, Skill commit, scenario set, raw output and evidence with the [evaluation result template](templates/evaluation-result.json). For L4 readiness, follow the [real-Agent evidence contract](standard/l4-evidence-contract.md). Structural validation is not L4 certification.  
   使用版本化场景开展评测，并通过[评测结果模板](templates/evaluation-result.json)记录宿主、模型、Skill Commit、场景集、原始输出和证据。L4 准入还必须遵循[真实 Agent 证据契约](standard/l4-evidence-contract.md)。结构校验通过不等于获得 L4 认证。

## Implementation roadmap | 实施路线图

Track factory delivery through the [sequenced implementation backlog](plans/implementation-roadmap.md). The task CLI creates execution records; the roadmap tracks repository-level milestones.

通过[分阶段实施路线图](plans/implementation-roadmap.md)跟踪工厂建设进度。当前任务 CLI 用于创建任务执行记录，路线图用于管理仓库级交付里程碑。

## Maturity levels | 成熟度等级

| Level / 等级 | Meaning / 定义 |
|---|---|
| **L0 — Prompt** | Role and instructions / 角色与指令 |
| **L1 — Workflow** | Explicit process and input/output contract / 明确流程与输入输出契约 |
| **L2 — Professional** | Domain knowledge and reusable methods / 专业领域知识与可复用方法 |
| **L3 — Engineered** | Tools, automation and independent checks / 工具、自动化与独立校验 |
| **L4 — Intelligent** | Demonstrated Agent decisions and recovery / 经真实验证的 Agent 决策与恢复能力 |
| **L5 — Production** | Continuous evaluation, monitoring and feedback loop / 持续评测、监控与反馈闭环 |

Levels are cumulative. Mandatory gates apply before any scoring or qualitative summary. Missing evidence is not a pass.

等级逐级累积。任何评分或定性结论都必须先满足对应准入门禁；缺少证据不能视为通过。

## Repository map | 仓库导航

| Path / 路径 | Purpose / 用途 |
|---|---|
| `standard/` | Normative lifecycle, architecture, factory, asset, README homepage, software development, host adapter, evaluation and governance contracts. / 生命周期、架构、工厂、资产、README 首页、软件开发、宿主适配、评测与治理规范。 |
| `rubrics/` | L0–L5 maturity model. / L0–L5 成熟度模型。 |
| `schemas/` | JSON Schemas for requests, assets, manifests and evaluation records. / 需求、资产、Manifest 和评测记录的 JSON Schema。 |
| `templates/` | Factory request, project skeleton, asset/Skill manifests, evaluation and review templates. / 工厂需求、项目骨架、资产与 Skill Manifest、评测和审查模板。 |
| `assets/` | Reference inventory and reusable engineering asset registry, including README homepage patterns. / 参考资产清单与可复用工程资产注册表，包含 README 首页模式。 |
| `evals/` | Scenario evaluation guidance. / 场景化评测指南。 |
| `plans/` | Sequenced Skill Factory implementation backlog. / Skill 工厂分阶段实施任务。 |
| `scripts/` | Deterministic validation and factory task tools. / 确定性校验与工厂任务工具。 |
| `tests/` | Tests for the standard and validators. / 标准与校验器测试。 |

## Development status and governance | 开发状态与治理

The standard is not yet declared production-ready. Development and validation work is being performed on a feature branch; no pull request or merge is initiated until production-readiness criteria have been met and reviewed.

本标准尚未宣布达到生产就绪状态。目前在功能分支上持续开发和验证；只有满足并通过生产就绪审查后，才会启动 Pull Request 和合并流程。

A maturity claim must identify the evaluated commit, Skill version, host/model context, scenario set, raw outcomes and supporting evidence. See [evaluation requirements](standard/evaluation.md) and [contribution rules](CONTRIBUTING.md).

任何成熟度结论都必须明确对应的评估 Commit、Skill 版本、宿主与模型环境、场景集、原始结果和支撑证据。详细要求请查看[评测规范](standard/evaluation.md)和[贡献规则](CONTRIBUTING.md)。

The normative core is host-neutral. Host-specific packaging and installation guidance belongs in adapters or implementation documentation, not in the core standard.

规范核心不绑定特定宿主。宿主专属的打包和安装说明应放在适配器或实现文档中，而不是写入核心标准。
