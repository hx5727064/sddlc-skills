# SDDLC Skills — AI-Native Software Development Lifecycle Skills

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **SDDLC = Supervised Development Lifecycle** — An AI-native, model-adaptive software development process framework.
>
> SDDLC = Supervised Development Lifecycle — 一套 AI 原生、模型自适应的软件开发流程框架。

---

## 中文说明

### 概述

SDDLC 是一套**AI 原生软件开发全流程技能体系**，将完整的软件开发生命周期沉淀为 OpenCode 可调用的 12 个技能（Skills），覆盖从项目启动到复盘改进的 8 个阶段。

### 核心理念

- **AI 原生**：不是传统流程 + AI 贴片，而是 AI 深度融入每个环节
- **三级模型（L/S/R）**：根据项目特征（团队规模、风险等级、AI 信任度）自动匹配流程深度
- **职责分离**：AI 执行 ≠ AI 验证，强制四层角色隔离
- **弹性裁剪**：没有"一刀切"的固定流程，所有环节都可按需裁剪
- **防护体系**：六道防护线 + 委托等级矩阵，平衡效率与质量

### 三层技能架构

| 层级 | 技能 | 职责 |
|------|------|------|
| 编排层 | **sddlc-initiator** | 项目启动器 — 8维评估、模型选择、AI角色配置 |
| 阶段层×8 | **sddlc-requirement** | 需求阶段 → PRD + 用户故事 |
| | **sddlc-planning** | 规划阶段 → WBS + 风险评估 |
| | **sddlc-architecture** | 架构阶段 → ADR + C4模型 |
| | **sddlc-development** | 开发阶段 → AI协作5步法 |
| | **sddlc-testing** | 测试阶段 → AI代码专项测试 |
| | **sddlc-release** | 发布阶段 → 蓝绿/金丝雀部署 |
| | **sddlc-operations** | 运维阶段 → SLO/事件管理 |
| | **sddlc-retrospective** | 复盘阶段 → 5Whys闭环改进 |
| 支撑层×3 | **sddlc-ai-crew** | AI角色配置与职责分离配置 |
| | **sddlc-quality-gate** | 108项门禁检查矩阵 |
| | **sddlc-templates** | 全套交付物模板库 |

### CLI 工具

```bash
python sddlc-cli.py init       # 项目初始化向导
python sddlc-cli.py ai-crew    # AI角色配置
python sddlc-cli.py gate       # 质量门禁检查
python sddlc-cli.py templates  # 模板管理
```

零外部依赖，纯 Python 标准库。

---

## English Description

### Overview

SDDLC (Supervised Development Lifecycle) is an **AI-native software development process framework** that encapsulates the complete software development lifecycle into 12 callable OpenCode Skills, covering 8 stages from project initiation to retrospective improvement.

### Core Principles

- **AI-Native**: AI is deeply integrated into every phase, not bolted onto a traditional process
- **Tri-Model (L/S/R)**: Automatically matches process depth to project characteristics (team size, risk level, AI trust level)
- **Segregation of Duties**: AI execution ≠ AI verification — mandatory 4-layer role isolation
- **Elastic Tailoring**: No one-size-fits-all process — every component can be customized
- **Guardrail System**: 6 defense lines + delegation level matrix balancing efficiency and quality

### Three-Layer Skill Architecture

| Layer | Skill | Responsibility |
|-------|-------|----------------|
| Orchestration | **sddlc-initiator** | Project kickoff — 8-dimension assessment, model selection, AI role assignment |
| Phase ×8 | **sddlc-requirement** | Requirements → PRD + User Stories |
| | **sddlc-planning** | Planning → WBS + Risk Assessment |
| | **sddlc-architecture** | Architecture → ADR + C4 Model |
| | **sddlc-development** | Development → 5-step AI Collaboration |
| | **sddlc-testing** | Testing → AI Code Testing |
| | **sddlc-release** | Release → Blue-Green/Canary Deploy |
| | **sddlc-operations** | Operations → SLO/Incident Management |
| | **sddlc-retrospective** | Retrospective → 5Whys Closure |
| Support ×3 | **sddlc-ai-crew** | AI Role Configuration & Segregation |
| | **sddlc-quality-gate** | 108-item Quality Gate Matrix |
| | **sddlc-templates** | Full Deliverable Template Library |

### CLI Tool

```bash
python sddlc-cli.py init       # Project initialization wizard
python sddlc-cli.py ai-crew    # AI role configuration
python sddlc-cli.py gate       # Quality gate inspection
python sddlc-cli.py templates  # Template management
```

Zero external dependencies, pure Python standard library.

---

## Quick Start / 快速开始

```bash
# 1. Clone the repository
git clone https://github.com/hx5727064/sddlc-skills.git

# 2. Run the project init wizard
cd sddlc-skills
python sddlc-cli.py init

# 3. Or install as OpenCode skills (copy skills/ to ~/.config/opencode/skills/)
```

## Directory Structure / 目录结构

```
sddlc-skills/
├── skills/                       # 12 OpenCode Skills
│   ├── sddlc-initiator/          #   Project kickoff
│   ├── sddlc-requirement/        #   Requirements
│   ├── sddlc-planning/           #   Planning
│   ├── sddlc-architecture/       #   Architecture
│   ├── sddlc-development/        #   Development
│   ├── sddlc-testing/            #   Testing
│   ├── sddlc-release/            #   Release
│   ├── sddlc-operations/         #   Operations
│   ├── sddlc-retrospective/      #   Retrospective
│   ├── sddlc-ai-crew/            #   AI crew config
│   ├── sddlc-quality-gate/       #   Quality gates
│   └── sddlc-templates/          #   Templates
├── sddlc-cli.py                  # CLI tool
├── sample-project/               # Sample project
├── docs/                         # Documentation
├── sddlc-skills-catalog.html     # Skills catalog
├── sddlc-skills-catalog.xlsx     # Catalog (Excel)
└── generate_skills_excel.py      # Excel generator
```

## License / 许可证

MIT
