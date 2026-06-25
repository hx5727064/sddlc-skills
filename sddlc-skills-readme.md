# SDDLC 12 技能体系

> SDDLC (Software Development Delivery Lifecycle) — 软件开发全流程技能体系
> 基于 13 份 SDDLC 文档，将完整软件开发流程沉淀为可调用的 OpenCode Skills

## 架构总览

```
┌─────────────────────────────────────────────────────────────────────┐
│  第1层：编排入口                                                     │
│  sddlc-initiator        项目启动器: 评估→选模型→配AI→启动            │
├─────────────────────────────────────────────────────────────────────┤
│  第2层：8个阶段执行技能（按SDLC顺序执行）                             │
│  sddlc-requirement     需求阶段      → 产出: PRD + 验收标准         │
│  sddlc-planning        项目规划      → 产出: 项目计划 + WBS         │
│  sddlc-architecture    架构设计      → 产出: ADR + C4 + API设计     │
│  sddlc-development     迭代开发      → 产出: 源码 + CI + AI代码     │
│  sddlc-testing         质量保障      → 产出: 测试报告 + 缺陷清单     │
│  sddlc-release         部署发布      → 产出: 发布计划 + 回滚方案     │
│  sddlc-operations      运维反馈      → 产出: SLO报告 + 事件记录     │
│  sddlc-retrospective   复盘改进      → 产出: 改进计划 → 闭环        │
├─────────────────────────────────────────────────────────────────────┤
│  第3层：3个支撑技能（跨阶段按需调用）                                 │
│  sddlc-ai-crew         AI角色配置    → 职责分离矩阵 + 委托等级       │
│  sddlc-quality-gate    阶段门禁      → 108项门禁检查矩阵             │
│  sddlc-templates       模板库        → PRD/ADR/WBS等全套模板        │
└─────────────────────────────────────────────────────────────────────┘
```

## 技能清单

| # | 技能 | 中文名 | 层级 | 类型 | 调用方式 |
|---|------|--------|------|------|---------|
| 1 | sddlc-initiator | 项目启动器 | 第1层 | 编排型 | `skill("sddlc-initiator")` |
| 2 | sddlc-requirement | 需求阶段 | 第2层 | 阶段执行型 | `skill("sddlc-requirement")` |
| 3 | sddlc-planning | 项目规划 | 第2层 | 阶段执行型 | `skill("sddlc-planning")` |
| 4 | sddlc-architecture | 架构设计 | 第2层 | 阶段执行型 | `skill("sddlc-architecture")` |
| 5 | sddlc-development | 迭代开发 | 第2层 | 阶段执行型 | `skill("sddlc-development")` |
| 6 | sddlc-testing | 质量保障 | 第2层 | 阶段执行型 | `skill("sddlc-testing")` |
| 7 | sddlc-release | 部署发布 | 第2层 | 阶段执行型 | `skill("sddlc-release")` |
| 8 | sddlc-operations | 运维反馈 | 第2层 | 阶段执行型 | `skill("sddlc-operations")` |
| 9 | sddlc-retrospective | 复盘改进 | 第2层 | 阶段执行型 | `skill("sddlc-retrospective")` |
| 10 | sddlc-ai-crew | AI角色配置 | 第3层 | 支撑型 | `skill("sddlc-ai-crew")` |
| 11 | sddlc-quality-gate | 阶段门禁 | 第3层 | 支撑型 | `skill("sddlc-quality-gate")` |
| 12 | sddlc-templates | 模板库 | 第3层 | 支撑型 | `skill("sddlc-templates")` |

## 调用方式

### 方式1：触发关键词（自动加载）

在 OpenCode 中输入以下关键词时，技能自动被识别：

| 技能 | 触发关键词 |
|------|-----------|
| sddlc-initiator | "项目启动", "项目评估", "流程裁剪" |
| sddlc-requirement | "需求阶段", "PRD", "需求收集" |
| sddlc-planning | "规划阶段", "WBS", "Sprint计划" |
| sddlc-architecture | "架构阶段", "技术选型", "ADR" |
| sddlc-development | "开发阶段", "Sprint", "AI协作" |
| sddlc-testing | "测试阶段", "QA", "测试策略" |
| sddlc-release | "发布阶段", "CI/CD", "上线" |
| sddlc-operations | "运维阶段", "SLO", "监控" |
| sddlc-retrospective | "复盘", "Retrospective" |
| sddlc-ai-crew | "AI配置", "责任链", "AI角色" |
| sddlc-quality-gate | "门禁检查", "质量门禁" |
| sddlc-templates | "模板", "PRD模板" |

### 方式2：手动加载

```python
skill("sddlc-initiator")       # 加载项目启动器
skill("sddlc-ai-crew")         # 加载AI配置
skill("sddlc-quality-gate")    # 加载门禁检查
# ... 任意技能同理
```

### 方式3：链式调用（推荐）

```
1. sddlc-initiator → 生成项目章程
2. initiator 自动调用 sddlc-ai-crew + sddlc-quality-gate
3. initiator 触发 sddlc-requirement 进入需求阶段
4. 每个阶段结束后自动触发下一阶段 + 门禁检查
```

## 完整的SDLC调用链路

```
sddlc-initiator
  ├── sddlc-ai-crew        (Step 3: 配置AI角色与职责分离)
  ├── sddlc-quality-gate   (Step 4: 定义阶段门禁标准)
  │
  ├──▶ sddlc-requirement  ── 需求阶段 ──→  产出: PRD
  │      └── sddlc-quality-gate (通过/拒绝)
  │      └── sddlc-templates (按需)
  ├──▶ sddlc-planning     ── 规划阶段 ──→  产出: 项目计划
  ├──▶ sddlc-architecture ── 架构阶段 ──→  产出: ADR+架构图
  ├──▶ sddlc-development  ── 开发阶段 ──→  产出: 源码+CI
  │      └── (可选) sddlc-ai-crew 配置具体任务AI
  ├──▶ sddlc-testing      ── 测试阶段 ──→  产出: 测试报告
  ├──▶ sddlc-release      ── 发布阶段 ──→  产出: 发布报告
  ├──▶ sddlc-operations   ── 运维阶段 ──→  产出: SLO报告
  └──▶ sddlc-retrospective─ 复盘阶段 ──→  产出: 改进计划 → 闭环
```

## 部署位置

```
~/.config/opencode/skills/
├── sddlc-initiator/SKILL.md
├── sddlc-requirement/SKILL.md
├── sddlc-planning/SKILL.md
├── sddlc-architecture/SKILL.md
├── sddlc-development/SKILL.md
├── sddlc-testing/SKILL.md
├── sddlc-release/SKILL.md
├── sddlc-operations/SKILL.md
├── sddlc-retrospective/SKILL.md
├── sddlc-ai-crew/SKILL.md
├── sddlc-quality-gate/SKILL.md
├── sddlc-templates/SKILL.md
```

## 关联文件

| 文件 | 说明 |
|------|------|
| `sddlc-skills-catalog.html` | 技能总目录HTML（可视化表格） |
| `sddlc-skills-catalog.xlsx` | 技能总目录Excel（带格式和筛选） |
| `generate_skills_excel.py` | Excel生成脚本 |

## 来源文档

- `doc/1-软件开发完整流程.md` — 8阶段流程、质量门禁、AI协作、Checklist
- `doc/3-AI协作指南.md` — AI人员配置框架与责任链
- `doc/6-项目实施模型与裁剪指南.md` — 8维度评估+L/S/R模型选择
- `doc/8-AI协作实操方案与多AI协同指南.md` — 多AI协作模式
- `doc/9-AI风险防护体系与自主执行架构.md` — 风险防护+委托等级
