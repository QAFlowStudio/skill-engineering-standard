# Skill 工程标准

[English](README.md) | [简体中文](README.zh-CN.md)

<p align="center">
  <strong>让 AI Agent Skill 从提示词走向可验证、可维护、可持续演进的工程项目。</strong>
</p>

<p align="center">
  <img alt="项目状态：开发与验证中" src="https://img.shields.io/badge/项目状态-开发与验证中-orange">
  <img alt="成熟度目标：L0 至 L5" src="https://img.shields.io/badge/成熟度模型-L0--L5-blue">
  <img alt="适用范围：跨领域" src="https://img.shields.io/badge/适用范围-跨领域-2ea44f">
</p>

本项目提供一套**跨领域、证据驱动的 Skill 工程标准与工厂基础设施**，帮助使用者把想法、需求和已有资料，逐步整理为结构清晰、边界明确、可校验、可评测的 Skill 项目。

标准不局限于软件开发；软件开发是当前优先建设的专业能力配置，覆盖需求、架构、前后端实现、集成审查、测试、发布部署和运维维护。

> **当前状态：** 标准与工厂能力持续开发、验证中，尚未宣称达到生产就绪或 L4。

## 核心能力

| 能力 | 解决的问题 | 当前提供的工程资产 |
|---|---|---|
| **跨领域 Skill 工厂标准** | 如何从想法和资料开始，形成可管理的 Skill 工程任务 | 工厂请求契约、任务生命周期 CLI 与初版项目生成器 |
| **可治理的资产复用** | 如何判断资产能否复用、来源是否可信、依赖和授权是否明确 | 资产注册表、Manifest、来源与摘要校验、解析契约 |
| **清晰的架构边界** | 如何避免把所有逻辑堆进提示词或单一脚本 | 生命周期、架构、资产接口和宿主适配契约 |
| **持续确认能力边界** | 如何在多轮沟通中保持 Skill 的专业职责稳定 | 必须做 / 禁止做 / 质量优化边界登记、显式确认流程和边界评测场景 |
| **自适应决策与过程留痕** | 如何区分事实、假设、未知和冲突，并按风险选择处理深度 | 决策台账与自适应路由 PoC |
| **可验证的质量与成熟度** | 如何证明 Skill 达到某个工程等级，而不是只看文档或 CI | Schema、校验脚本、场景评测、L0–L5 模型 |
| **面向真实宿主的交付边界** | 如何区分 Skill 核心能力与不同 Agent 宿主的打包方式 | Codex / Claude Code 宿主适配契约与初版打包 CLI |

## 标准工作流程

从输入识别到工程验证，按任务规模、风险和证据情况选择必要步骤；不是每个 Skill 都必须实现所有工具或覆盖所有领域阶段。

<p align="center">
  <img src="assets/skill-factory-workflow.svg" width="85%" alt="Skill 工程工厂从需求输入、决策路由、资产审查、工程生成到 Agent 评测和持续改进的完整流程图">
</p>

**当前实现边界：** 仓库已提供工厂任务 CLI、初版资产解析器、决策台账与路由 PoC、Schema 和自动化测试。初版确定性项目生成器可根据经过校验的需求或合格工厂任务生成工程候选项目；文件系统打包/安装 CLI 可为 Codex CLI 和 Claude Code CLI 构建独立包。模型辅助领域实现和已批准资产组合仍在建设中。宿主实际发现、调用、运行时权限检查及 L4 真实行为证据尚未验证。流程图描述目标标准流程，不代表所有环节都已自动化。

## 典型使用场景

- **规划并生成 Skill：** 输入目标、使用者、业务范围和约束，形成结构化工厂请求与可跟踪任务，并生成供审查的双语工程候选项目。
- **评估已有 Skill：** 对照生命周期、架构、资产和成熟度契约检查工程完整性，识别证据缺口。
- **复用已有工程资产：** 检查资产来源、版本、文件摘要、依赖、宿主兼容性和许可状态；未经批准的候选资产不能直接进入生产复用。
- **验证复杂决策：** 使用事实/假设/未知/冲突台账和风险路由 PoC，验证是否正确澄清、升级或阻断。
- **评估 Agent 实际表现：** 使用场景集记录宿主、模型、Skill Commit、原始输出和决策/恢复证据。

## 工程交付与质量门禁

项目交付不以“生成了文件”作为完成标准。至少需要明确：

- **范围与输入：** 目标、用户、来源材料、约束、依赖和非目标。
- **能力边界：** 每轮对话都区分核心职责、禁止事项、范围内质量优化和未确认的范围变化；新增边界必须明确确认，已确认且未变化的内容不反复询问。
- **工程结构：** Skill Manifest、资产 Manifest、目录结构及宿主适配边界。
- **过程与决策：** 事实、假设、未知、冲突、审批点和关键决策记录。
- **验证结果：** Schema、静态校验、自动化测试和真实 Agent 场景结果分别报告，不混为一谈。
- **交付状态：** 已完成、部分完成、阻断、待确认和未验证事项均需如实呈现。

### L0–L5 成熟度模型

| 等级 | 能力定义 | 关键证据方向 |
|---|---|---|
| **L0 — Prompt** | 角色与指令 | 指令边界清晰 |
| **L1 — Workflow** | 明确流程与输入输出契约 | 流程可遵循、交付可识别 |
| **L2 — Professional** | 专业知识与可复用方法 | 领域方法和质量标准 |
| **L3 — Engineered** | 工具、自动化与独立校验 | 工程测试和可重复验证 |
| **L4 — Intelligent** | 真实 Agent 决策、推理与异常恢复 | Codex、Claude Code 等真实宿主行为证据 |
| **L5 — Production** | 持续评测、监控与反馈闭环 | 生产运行数据和持续改进记录 |

等级逐级累积。**CI PASS 不等于 L4；脚本测试通过也不能替代真实 Agent 行为验证。** 缺少必需证据时，不得判定达到对应等级。

## 能力边界与治理原则

- **不绑定单一领域：** 核心标准跨领域适用，专业能力通过独立 Profile 扩展。
- **不把提示词等同于工程能力：** 指令、参考资料、确定性工具、模型推理和外部集成应有清晰边界。
- **不把候选资产当作已批准资产：** 必须审查来源、许可、依赖、完整性和兼容性。
- **不夸大自动化程度：** 规划能力、PoC、已实现工具和真实 Agent 验证结果分别标注。
- **保留人的决策权：** 涉及外部副作用、权限、数据或高风险操作时，必须明确审批和恢复边界。
- **不以文档替代证据：** 成熟度、可靠性和宿主兼容性声明必须能追溯到具体验证记录。

## 文档导航

按使用目的进入对应规范和模板；快速开始命令也放在这里，避免首页变成完整操作手册。

| 我想…… | 从这里开始 |
|---|---|
| 了解标准总体设计 | [生命周期规范](standard/lifecycle.md) · [架构规范](standard/architecture.md) |
| 创建和跟踪 Skill 工程任务 | [工厂规范](standard/factory.md) · [任务生命周期](standard/factory-task-lifecycle.md) · [工厂请求模板](templates/factory-request.json) |
| 生成 Skill 工程候选项目 | [项目生成器契约](standard/project-generator-contract.md) · `python scripts/generate_skill.py --request templates/factory-request.json --output ./generated/example-skill` |
| 开始执行基础检查 | `python -m pip install -r requirements-dev.txt`<br>`python scripts/validate_schemas.py`<br>`python -m pytest -q` |
| 了解资产复用和授权边界 | [资产接口契约](standard/asset-contract.md) · [资产解析契约](standard/asset-resolution-contract.md) · [资产注册表](assets/registry.json) |
| 规划软件开发类 Skill | [软件开发全生命周期 Profile](standard/software-development-profile.md) |
| 在 Codex 中直接使用 Skill 工程工厂 | [工厂 Meta-Skill](factory-skill/SKILL.md) · [真实宿主冒烟测试](evals/factory-skill-codex-smoke-test.md) · `python scripts/build_factory_skill.py --output ./dist/skill-engineering-factory` |
| 为 Agent 宿主打包和安装 Skill | [宿主适配契约](standard/host-adapter-contract.md) · [本地安装指南](docs/local-installation.md) · `python scripts/package_skill.py --source ./generated/example-skill --host codex-cli --output ./dist/example-skill-codex` |
| 评估成熟度与 Agent 行为 | [L0–L5 成熟度模型](rubrics/L0-L5-maturity-model.md) · [评测规范](standard/evaluation.md) · [L4 证据契约](standard/l4-evidence-contract.md) |
| 查看建设进度 | [实施路线图](plans/implementation-roadmap.md) · [场景评测集](evals/scenarios/README.md) |
| 参与贡献 | [贡献指南](CONTRIBUTING.md) |

## 项目状态

当前重点是补齐从标准、资产治理和确定性校验，到真实 Agent 行为验证之间的工程链路。仓库仍处于开发与验证阶段，尚未宣布生产就绪；达到生产级门槛并完成审查前，不会启动合并流程。

核心规范保持宿主中立。宿主专属安装、打包和运行要求应由适配器或实现文档承载。

---

<sub>English documentation: [README.md](README.md) · 本项目的成熟度声明以可复核证据为准。</sub>
