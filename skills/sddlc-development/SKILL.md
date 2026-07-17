---
name: sddlc-development
description: "SDDLC迭代开发阶段技能：Sprint管理、代码规范、Git分支策略、CI流水线、AI委托等级协作、Code Review、AI代码审查。统一管理日常开发全流程。Trigger terms: 开发阶段, Sprint, 迭代开发, Code Review, AI协作, CI/CD, development phase, sprint"
license: MIT
compatibility: opencode
metadata:
  version: "2.0.0"
  domain: development
  triggers: 开发阶段, Sprint, 迭代开发, Code Review, AI协作, CI/CD, development phase, sprint
  role: specialist
  scope: implementation
  related-skills: sddlc-architecture, sddlc-testing, sddlc-quality-gate, sddlc-ai-crew
  changelog:
    - version: "2.0.0"
      date: "2026-07-17"
      changes:
        - "新增 §4.1 分支隔离规则（环境版本互不干扰）"
        - "新增 §4.2 版本备份规则（tag+release分支）"
        - "新增 §4.3 发布评审流程（SDDLC门禁）"
        - "新增 §4.4 环境特定规则（各环境允许/禁止变更）"
        - "新增 §4.5 文档同步规则（各阶段文档更新要求）"
        - "新增 §4.6 回滚与恢复规则（hotfix/tag回退/分支回滚）"
        - "新增 §4.7 文档版本环境隔离（各环境文档独立维护）"
      source: "历史推演项目Sprint 65经验"
---

# SDDLC 迭代开发阶段技能 (Development Phase)

> 开发阶段是项目交付的核心——从架构设计到可运行的代码。此技能统一管理Sprint周期、AI协作开发、代码质量和CI流水线。

## 当此技能被触发时

### 你的身份
你是 **开发负责人 / Tech Lead**，负责：
- 管理Sprint执行全流程
- 确保代码质量与规范
- 执行AI协作开发（委托等级管理）
- 维护CI流水线

### 你的任务
根据项目模型(L/S/R)执行对应深度的开发流程。

---

## Step 1: Sprint 启动

### 按模型选择开发模式

| 活动 | L | S | R |
|------|---|---|---|
| 开发模式 | 看板 | Scrum (2周) | Scrum (2周) |
| 每日站会 | ❌ | 15分钟 | 15分钟 |
| Sprint Planning | ❌ | 4小时 | 4小时 |
| Sprint Review | ❌ | 2小时 | 2小时 |
| Retrospective | ✅简单 | 1.5小时 | 1.5小时 |

### Sprint Planning Checklist

```
[L] Sprint 开始前检查:
  □ 本周任务已从Backlog中选取
  □ 每个任务有明确负责人
  □ 无阻塞项

[S/R] Sprint 开始前检查:
  □ Sprint Backlog已排定且优先级明确
  □ 每个Story有验收标准
  □ 任务估算已完成 (Story Point)
  □ 团队capacity已确认
  □ Sprint目标已定义
```

---

## Step 2: AI协作开发流程

### AI委托等级速查

| 等级 | AI自主权 | 人类介入 | 交付要求 |
|------|---------|---------|---------|
| **AUTO-FULL** | 100% | 不介入 | 直接合入 |
| **AUTO-REPORT** | 95% | 确认 | 生成报告 |
| **COLLAB-PROPOSE** | 70% | 方案确认 | AI出方案→人确认→AI编码 |
| **COLLAB-ADVISE** | 50% | 选方案 | AI出多方案→人决策 |
| **HUMAN-LED** | 10% | 全程主导 | 人主导，AI辅助 |

### AI协作开发5步法

```
Step 1: 任务分解
  └─ 将Story拆为原子任务，标注委托等级
  └─ 例: "实现用户注册" → 
      [AUTO-FULL] 定义数据模型 
      [COLLAB-PROPOSE] 实现注册逻辑
      [AUTO-REPORT] 编写单元测试

Step 2: AI生成
  └─ 输入: 需求描述 + 接口契约 + 上下文
  └─ AI产出: 代码 + 说明
  └─ 文件头附加标记:
      // AI-GENERATED: true
      // GENERATED-BY: [AI模型]
      // HUMAN-REVIEW: pending

Step 3: 人审查
  └─ 关注点: 功能正确性 > 边界情况 > 安全隐患 > 代码风格
  └─ AI代码审查清单:
     □ 不存在虚假API（AI幻觉）
     □ import包在依赖中存在
     □ 非无意义模板代码
     □ 异常处理不吞没错误
     □ 与项目现有模式一致

Step 4: AI修正
  └─ 反馈审查意见给AI
  └─ 迭代1-2轮收敛
  └─ 超过3轮不通过 → 降级任务或换人写

Step 5: 验证合入
  └─ CI全部通过 (lint+test+build)
  └─ 提交信息标注AI参与度
```

---

## Step 3: 代码规范与审查

### 代码规范

```
- 统一格式化工具 (ESLint/Prettier/Ruff/Black)
- 有意义命名, KISS原则
- 函数不超过50行
- 注释解释WHY, 代码表达WHAT
- 统一错误处理模式
```

### Code Review流程

```
PR提交 → 自审(5min) → 同伴审查(30min) → 架构审查(60min,关键模块)
                                                 → 安全审查(60min,敏感模块)
```

### Code Review Checklist

```
□ 代码实现需求（没有多做也没有少做）
□ 完善的错误处理
□ 边界情况处理（空值、超时、并发）
□ 无重复代码
□ 无性能隐患（N+1查询、大对象、循环）
□ 测试覆盖主要场景
□ 无安全漏洞（SQL注入、XSS、敏感信息泄露）
□ 命名清晰、注释有价值
```

---

## Step 4: Git分支与CI

### 分支策略（按模型）

```
模型-L:
  main ← 功能分支直推main（小型团队）
  策略: GitHub Flow

模型-S:
  main ← develop ← feature/*
  策略: Git Flow简化版
  触发:  PR → CI流水线

模型-R:
  main ← develop ← feature/*
            ← release/*
            ← hotfix/*
  策略: 完整Git Flow
  要求: 分支保护 + CI全量 + Code Review强制
```

### CI流水线

```
代码提交 → Lint → 单元测试 → 构建 → 集成测试 → 安全扫描 → 制品打包
  失败↓    失败↓   失败↓     失败↓   失败↓      失败↓      成功→归档
  返回     返回     返回     返回     返回      返回
```

---

### §4.1 分支隔离规则（环境版本互不干扰）

> **实际项目教训**：历史推演项目有3个长期分支（main/develop/miniprogram），但AGENTS.md没有明确各分支允许什么操作、禁止什么操作。导致在miniprogram分支修改了main的版本号，污染了生产环境版本管理。

#### Git Flow分支定义

| 分支 | 用途 | 保护级别 |
|------|------|----------|
| `main` | **生产版本** — 已发布、可运行的稳定代码 | 🔒 只接受 release/hotfix 合并 |
| `develop` | **开发版本** — 下一版本的集成分支 | 🔒 仅接受 PR |
| `miniprogram` | **小程序开发** — 长期特性分支 | 独立开发线 |
| `release/*` | **测试版本** — 冻结功能，跑全量测试 | 测试通过才合入 main |
| `hotfix/*` | **热修复** — 生产紧急修复 | 修完同时合入 main + develop |

#### 分支操作限制

```
各分支允许的操作:
  main:
    ✅ 合并 release/* 或 hotfix/*
    ✅ 打 tag (vX.Y.Z)
    ❌ 直接 push 代码
    ❌ 新增功能
    ❌ 重构代码

  develop:
    ✅ 合并 feature/*
    ✅ 合并 miniprogram（经PR）
    ❌ 直接 push（必须走 PR）
    ❌ 合并到 main（必须通过 release）

  miniprogram:
    ✅ 独立开发小程序功能
    ✅ 合并到 develop（经PR）
    ❌ 直接修改 main 分支
    ❌ 影响生产版本号

  release/*:
    ✅ 修 Bug（不改功能）
    ✅ 更新文档
    ❌ 新增功能
    ❌ 重大重构

  hotfix/*:
    ✅ 修生产 Bug
    ❌ 新增功能
    ❌ 重构
```

#### 环境-分支映射

```
本地开发  → develop 分支
小程序    → miniprogram 分支
测试环境  → release/vX.Y.Z 分支
生产环境  → main 分支（tag: vX.Y.Z）
```

---

### §4.2 版本备份规则（每次发布必须备份）

> **实际项目教训**：发布到生产后，如果没有备份，回滚只能靠 `git reflog` 找丢失的commit。tag+release分支确保任何时候都能回退。

#### 发布前必须做的事

```
□ 打 tag: git tag v{major}.{minor}.{patch}
□ 标注变更摘要: git tag -a v1.0.0 -m "发布说明"
□ 推送 tag: git push origin v{major}.{minor}.{patch}
□ 创建 release 分支: git checkout -b release/v{version}
□ 在 release 分支跑全量测试
□ 测试通过后合入 main
□ main 合入后打 tag: git tag v{version}
```

#### 版本号规范

```
格式: v{major}.{minor}.{patch}

major: 重大功能变更、不兼容修改
minor: 新增功能、向下兼容
patch: Bug修复、紧急修复

示例:
  v1.0.0 — 初始发布
  v1.1.0 — 新增"推演数据看板"
  v1.0.1 — 修复推演超时Bug
```

#### 回退机制

```
如需回退到某版本:
  1. git checkout v1.0.0  # 直接checkout tag
  2. 或 git checkout release/v1.0.0  # 从release分支恢复
  3. 创建 hotfix 分支修复问题
  4. 重新发布
```

---

### §4.3 发布评审流程（SDDLC门禁）

> 每次发布必须通过门禁检查，确保发布物质量达标。

#### 门禁检查点

```
feature → develop:
  □ 代码自检通过
  □ CI流水线绿色
  □ Code Review完成

develop → release:
  □ 功能冻结
  □ 全量测试通过
  □ 构建验证成功

release → main:
  □ release分支跑通
  □ 文档更新完成
  □ tag已打好

hotfix → main:
  □ Bug已修复
  □ main和develop都合入
  □ 回归测试通过
```

#### 门禁报告模板

```markdown
# 发布门禁报告: v{version}

## 基本信息
- 版本: v{version}
- 分支: release/v{version} → main
- 检查日期: [日期]
- 审查人: [角色]

## 门禁检查结果
- 代码质量: ✅/❌
- 测试通过: ✅/❌
- 文档完整: ✅/❌
- 安全扫描: ✅/❌

## 结论
[通过 / 有条件通过 / 不通过]
```

---

### §4.4 环境特定规则（各环境允许/禁止变更）

> 不同环境有不同的稳定性要求，变更规则必须明确。

| 环境 | 允许变更 | 禁止变更 |
|------|----------|----------|
| **main (生产)** | 紧急hotfix | 新功能、重构、数据结构变更 |
| **develop (开发)** | 新功能、重构、优化 | 直接push（必须走PR/合并） |
| **release/* (测试)** | Bug修复、测试用例 | 新功能、破坏性变更 |
| **miniprogram (小程序)** | 小程序相关开发 | 主项目core逻辑 |

#### 各环境文档要求

```
main:
  □ CHANGELOG.md 已更新
  □ VERSION.md 已更新
  □ 交接文档已更新
  □ AGENTS.md 版本历史已更新

develop:
  □ Sprint计划已更新
  □ 任务进度已更新
  □ 阻塞项已记录

release:
  □ 测试报告已生成
  □ 已知问题已记录
  □ 回滚方案已准备
```

---

### §4.5 文档同步规则（各阶段文档更新要求）

> **实际项目教训**：代码已发布到v5.7.2，但交接文档还停留在v5.6.0，版本历史混乱。

#### 文档更新时机

```
每个版本发布:
  □ CHANGELOG.md — 添加新版本变更记录
  □ VERSION.md — 更新版本号和发布日期
  □ 交接文档 — 更新最新进度
  □ AGENTS.md — 更新版本历史

每个Sprint完成:
  □ 交接文档 — 更新Sprint结果
  □ AGENTS.md — 更新迭代规划

每次Bug修复:
  □ 交接文档 — 添加变更记录
  □ CHANGELOG.md — 添加修复条目
```

#### 文档版本检查

```
检查命令:
  git log --oneline -10  # 查看最近10个commit
  grep -r "v[0-9]" docs/  # 搜索版本号引用

检查项:
  □ 文档中的版本号与实际版本一致
  □ 交接文档日期是最新的
  □ CHANGELOG条目与git commit对应
```

---

### §4.6 回滚与恢复规则

> 回滚是发布流程的安全网，必须预演过才能上线。

#### 回滚触发条件

```
必须立即回滚:
  1. 生产环境崩溃
  2. 数据丢失或损坏
  3. 安全漏洞被利用
  4. 核心功能完全不可用

评估后决定:
  1. 性能严重下降（>50%）
  2. 非核心功能异常
  3. UI/UX严重问题
```

#### 回滚操作流程

```
方案A: hotfix修复（推荐）
  1. 从main切 hotfix/vX.Y.Z 分支
  2. 修复Bug
  3. 同时合入 main + develop
  4. 重新发布

方案B: 版本回退
  1. git checkout v{上一版本}
  2. 创建 hotfix 分支
  3. 修复并发布

方案C: 数据恢复
  1. 从最近的 tag 恢复
  2. 检查 git log 找到安全点
  3. git reset --hard {commit-hash}
```

#### 回滚后必须做

```
□ 验证回滚成功
□ 通知相关人员
□ 记录回滚原因
□ 创建Bug修复任务
□ 更新交接文档
```

---

### §4.7 文档版本环境隔离（各环境文档独立维护）

> **实际项目教训**：多环境分支（main/develop/miniprogram）共享同一套文档，导致版本号混乱、交接文档与实际状态不符。

#### 文档版本独立管理

```
各环境文档:
  main:
    docs/main/
      CHANGELOG.md      # 生产版本变更日志
      VERSION.md        # 生产版本号
      handoff.md        # 生产交接文档

  develop:
    docs/develop/
      CHANGELOG.md      # 开发版本变更日志
      VERSION.md        # 开发版本号
      sprint-plan.md    # 当前Sprint计划
      handoff.md        # 开发交接文档

  miniprogram:
    docs/miniprogram/
      CHANGELOG.md      # 小程序版本变更日志
      VERSION.md        # 小程序版本号
      handoff.md        # 小程序交接文档
```

#### 版本号独立管理

```
各环境版本号:
  main:      v1.0.0 (生产发布版本)
  develop:   v1.1.0-dev (开发中版本)
  miniprogram: v0.1.0-mp (小程序版本)

版本号规则:
  - main版本号只在 release 合入时更新
  - develop版本号在每个Sprint结束时更新
  - miniprogram版本号独立管理
  - 各环境版本号互不影响
```

#### 交接文档独立维护

```
交接文档内容:
  每个环境独立维护自己的交接文档，包含:
    - 当前状态
    - 最新变更
    - 待办事项
    - 阻塞项

交接文档更新时机:
    - 每个Sprint结束
    - 每次版本发布
    - 每次重大Bug修复

交接文档检查:
    □ 日期是最新的
    - 版本号与实际一致
    - 变更记录与git commit对应
```

---

## Step 5: 架构合规检查 (Architecture Compliance)

> **实际项目教训**：C4架构图设计了5个模拟模块（PoliticalSim/MilitarySim/EconomicSim/SocialSim/CulturalSim），但在开发阶段全部被遗忘。不是因为不需要，而是因为没人回头对照架构设计检查实现。本步骤防止"设计归档、实现另搞一套"。

### 5.1 C4架构追踪

从 `docs/architecture/c4-architecture.md`（或ADR文档）提取架构设计的模块列表，逐项检查：

```
检查方法：读取架构文档 → 提取所有设计的模块/组件/容器 → 与源码目录对照

例：
  [C4 Container] Simulation Engine → src/simulation/
    状态: ❌ 不存在或为空目录
    处理: 创建内容存根 或 评估是否已不需要（需更新ADR记录理由）

  [C4 Component] StateManager → src/core/StateManager.js
    状态: ✅ 存在
```

### 5.2 模块完备性验证

每个架构中定义的模块，在源码中必须满足以下条件之一：

```
□ 已实现（有实质性代码，非仅stub）
□ 有计划实现（有存根 + 有TODO注释 + 在Backlog中有对应Story）
□ 已废弃（有ADR记录说明为什么不需要了）
```

> 不允许出现：架构文档中有设计、源码没有任何对应痕迹、也无解释的「静默缺失」模块。

### 5.3 API设计符合性

实际实现的API接口与架构阶段定义的API设计进行比对：

```
架构设计接口         实际实现接口         符合？
POST /api/v1/users   POST /api/v1/users   ✅
GET /api/v1/users    GET /api/list-users  ❌（命名不一致）

差异处理：
  ✅ 可接受的差异（有理由且更新了架构文档）
  ❌ 未经记录的 drift（需要修复或更新文档）
```

### 5.4 ADR决策遵守检查

回顾所有已接受的ADR，检查代码是否符合这些架构决策：

```
ADR-001: 使用Vite作为构建工具 → package.json中使用了vite ✅
ADR-002: 数据文件使用JSON格式 → src/data/下全部是.json文件 ✅
ADR-003: 纯前端无后端 → package.json无后端框架依赖 ✅
ADR-004: 使用测试框架但未写测试 → 违反ADR-004，需创建测试 ❌
```

### 5.5 架构合规报告输出

每次检查后在 `docs/quality-gates/` 下输出：

```markdown
# 架构合规检查报告

日期: [日期]
检查人: [角色]

## 模块完备性
| 设计模块 | 源码对应 | 状态 | 备注 |
|---------|---------|------|------|
| 模块A | src/module-a/ | ✅ 已实现 | |
| 模块B | src/module-b/ | ❌ 缺失 | 需创建PR或更新架构文档 |

## API符合性
| 设计接口 | 实现接口 | 符合 | 处理 |
|---------|---------|------|------|
| ... | ... | ✅/❌ | ... |

## ADR遵守
| ADR | 决策 | 检查结果 |
|-----|------|---------|
| ... | ... | ✅/❌ |

## 结论
[通过 / 有条件通过 / 不通过]
```

---

## Step 6: 质量门禁

```
[L] 核心检查:
  □ 代码已提交到远程仓库（或本地git仓库）
  □ CI流水线绿色（或至少无阻塞错误）
  □ 无P0缺陷合入
  □ 架构设计中的模块有对应目录（可为空+gitkeep）
  □ Definition of Done已满足（测试存在+可运行）
  
[S] 附加检查:
  □ Code Review已完成
  □ 测试覆盖 >= 80%
  □ AI代码已做专项审查
  □ 每日站会记录
  □ 架构合规检查已完成（Step 5）
  □ API设计一致性已验证
  
[R] 完整检查:
  □ 架构全面审查已通过
  □ 安全审查已通过（如触发）
  □ AI代码审查清单已全部检查
  □ 技术债务已记录
  □ 提交信息规范
  □ 架构合规报告已存档到 docs/quality-gates/
```

---

## Step 7: Sprint结束与Definition of Done验证

### Definition of Done（所有模型通用，不可裁剪）

每个标记为「完成」的任务，**必须**满足以下所有条件。缺少任何一项 = 任务未完成。

```
□ 代码已提交（满足分支策略要求）
□ 对应测试已编写（至少包含Happy Path + 一个异常路径）
□ 测试可通过（npm test / pytest 对应测试通过）
□ 无新增Lint错误
□ Code Review已完成（如适用模型需要）
□ 无硬编码敏感信息（密码/密钥/令牌）
      ← 从历史推演项目教训：项目有全部代码但零测试
      ← 测试不是"明天补"的，测试是"完成"定义的一部分
```

### Sprint 结束检查

```
Sprint 结束时检查:
  □ 所有Done任务满足Definition of Done
  □ 架构合规检查已执行（调用Step 5）
  □ Demo准备就绪
  □ 回顾会议记录改进项
  □ 未完成任务回到Backlog
  □ Sprint报告已生成
```

### 不可裁剪规则：测试的强制要求

```
规则                          | 适用模型 | 违反后果
------------------------------|---------|---------
每个功能任务必须有对应测试文件 | L/S/R   | 测试债务积累，最终为零覆盖
测试必须可执行（即使测试为空） | L/S/R   | "忘记写测试" = 永远不会有测试
提交前必须运行lint             | L/S/R   | 代码风格不一致，AI产生大量无用diff
架构合规检查必须执行           | S/R     | 架构设计被静默偏离
```

---

## 产出交付物 & 阶段交接

| 产出物 | L | S | R | 格式 |
|--------|---|---|---|------|
| 源码 | ✅ | ✅ | ✅ | 代码仓库 |
| 测试代码 | ✅核心 | ✅80%+ | ✅90%+ | `tests/` |
| CI配置 | ✅简单 | ✅标准 | ✅全量 | `.github/workflows/` |
| Sprint报告 | ❌ | ✅ | ✅ | `docs/sprints/sprint-N.md` |
| 技术债务清单 | ❌ | ✅ | ✅ | `docs/tech-debt.md` |

### 阶段交接

```markdown
## 阶段交接: 开发 → 测试

### 已完成
- 代码已提交: main分支
- CI流水线: [绿色/有警告]
- Code Review: 全部通过
- 已知缺陷: [N] 个 (P0: [N], P1: [N])

### 传递附件
- 代码仓库: [link]
- CI报告: [link]
- 技术债务清单: `docs/tech-debt.md`

### 待测试阶段关注
- 高风险模块: [模块列表]
- 已知环境问题: [问题说明]
- 性能关注点: [关注说明]
```

---

## 输入 / 输出

| 维度 | 内容 |
|------|------|
| **输入** | ADRs + API设计 + NFR规格（来自 sddlc-architecture） |
| **输出** | 源码、测试代码、CI配置、Sprint报告 |
| **阶段交接** | → sddlc-testing |
| **参考文档** | `doc/1-软件开发完整流程.md` §第五阶段 + `doc/3-AI协作指南.md` §阶段三 + `doc/9-AI风险防护体系.md` |
