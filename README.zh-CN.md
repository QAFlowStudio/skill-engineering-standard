# Skill 工程标准

[English](README.md) | [简体中文](README.zh-CN.md)

**面向 AI Agent Skill 的版本化、证据驱动工程标准与生产工厂。**

本仓库定义如何将一个想法或一组原始资料，转化为可维护、可测试、适配不同宿主的完整 Skill 工程项目，而不只是生成一个 Prompt 或 SKILL.md。标准适用于所有专业领域，并重点增强软件开发领域，覆盖需求、架构、前后端实现、测试、发布、部署与维护。

> **状态：** 标准开发与验证进行中  
> **目标：** 达到可生产使用的 v1.0

## 本标准涵盖的内容

- **从想法到项目的 Skill 工厂：** 支持持续澄清、任务跟踪和完整项目交付。
- **版本化资产注册表：** 明确资产接口、依赖、来源、权利与兼容性门禁，并沉淀可复用的项目首页 README 设计体系。
- **架构边界：** 区分指令、参考资料、确定性工具、模型推理与外部集成。
- **L0–L5 成熟度模型：** 定义逐级累积的成熟度等级、准入门禁和证据要求。
- **工程契约：** 提供机器可读 Manifest、Schema、校验、场景化 Agent 评测与发布治理。
- **宿主适配器：** 将 Skill 核心能力与 Codex、Claude Code 等宿主的打包方式分离。

## 核心原则

成熟度由真实能力和可核验证据决定，而不是由目录结构、代码数量、README 描述或 CI 徽章决定。自动化检查只能证明其实际覆盖的检查项，不能代替真实 Agent 使用 Skill 的行为验证。

## 快速开始

1. **阅读标准：** 从[生命周期规范](standard/lifecycle.md)、[架构规范](standard/architecture.md)和[Skill 工厂规范](standard/factory.md)开始。
2. **描述需求：** 使用[工厂需求模板](templates/factory-request.json)描述想法、目标和约束。
3. **检查可复用资产：** 查看[资产注册表](assets/registry.json)、[资产接口契约](standard/asset-contract.md)、[已批准资产解析契约](standard/asset-resolution-contract.md)、[项目首页 README 规范](standard/project-homepage-readme-contract.md)和[软件开发全生命周期能力规范](standard/software-development-profile.md)。注册表中的候选资产不代表已获准用于生产项目。
4. **创建可跟踪任务：** 按照[工厂任务生命周期](standard/factory-task-lifecycle.md)创建任务：
   `python scripts/factory.py create-task --request <request.json> --workspace .`
5. **定义 Skill 项目：** 从 [Skill Manifest 模板](templates/skill-manifest.json)和[资产 Manifest 模板](templates/asset-manifest.json)开始；宿主打包边界请参考 [Codex/Claude Code 适配契约](standard/host-adapter-contract.md)。
6. **明确目标等级：** 使用 [L0–L5 成熟度标准](rubrics/L0-L5-maturity-model.md)确定目标等级和准入要求。
7. **执行工程检查：** 安装开发依赖并执行：
   ```bash
   python -m pip install -r requirements-dev.txt
   python scripts/validate_schemas.py
   python -m pytest -q
   ```
8. **验证真实 Agent 行为：** 使用版本化场景开展评测，并通过[评测结果模板](templates/evaluation-result.json)记录宿主、模型、Skill Commit、场景集、原始输出和证据。L4 准入还必须遵循[真实 Agent 证据契约](standard/l4-evidence-contract.md)。结构校验通过不等于获得 L4 认证。

## 实施路线图

通过[分阶段实施路线图](plans/implementation-roadmap.md)跟踪工厂建设进度。当前任务 CLI 用于创建任务执行记录，路线图用于管理仓库级交付里程碑。

## 成熟度等级

| 等级 | 定义 |
|---|---|
| **L0 — Prompt** | 角色与指令 |
| **L1 — Workflow** | 明确流程与输入输出契约 |
| **L2 — Professional** | 专业领域知识与可复用方法 |
| **L3 — Engineered** | 工具、自动化与独立校验 |
| **L4 — Intelligent** | 经真实验证的 Agent 决策与恢复能力 |
| **L5 — Production** | 持续评测、监控与反馈闭环 |

等级逐级累积。任何评分或定性结论都必须先满足对应准入门禁；缺少证据不能视为通过。

## 仓库导航

| 路径 | 用途 |
|---|---|
| `standard/` | 生命周期、架构、工厂、资产、README 首页、软件开发、宿主适配、评测与治理规范。 |
| `rubrics/` | L0–L5 成熟度模型。 |
| `schemas/` | 需求、资产、Manifest 和评测记录的 JSON Schema。 |
| `templates/` | 工厂需求、项目骨架、资产与 Skill Manifest、评测和审查模板。 |
| `assets/` | 参考资产清单与可复用工程资产注册表，包含 README 首页模式。 |
| `evals/` | 场景化评测指南。 |
| `plans/` | Skill 工厂分阶段实施任务。 |
| `scripts/` | 确定性校验与工厂任务工具。 |
| `tests/` | 标准与校验器测试。 |

## 开发状态与治理

本标准尚未宣布达到生产就绪状态。目前在功能分支上持续开发和验证；只有满足并通过生产就绪审查后，才会启动 Pull Request 和合并流程。

任何成熟度结论都必须明确对应的评估 Commit、Skill 版本、宿主与模型环境、场景集、原始结果和支撑证据。详细要求请查看[评测规范](standard/evaluation.md)和[贡献规则](CONTRIBUTING.md)。

规范核心不绑定特定宿主。宿主专属的打包和安装说明应放在适配器或实现文档中，而不是写入核心标准。
