---
name: sddlc-development
description: "SDDLC迭代开发阶段技能：Sprint管理、代码规范、Git分支策略、CI流水线、AI委托等级协作、Code Review、AI代码审查。统一管理日常开发全流程。Trigger terms: 开发阶段, Sprint, 迭代开发, Code Review, AI协作, CI/CD, development phase, sprint"
license: MIT
compatibility: opencode
metadata:
  version: "1.0.0"
  domain: development
  triggers: 开发阶段, Sprint, 迭代开发, Code Review, AI协作, CI/CD, development phase, sprint
  role: specialist
  scope: implementation
  related-skills: sddlc-architecture, sddlc-testing, sddlc-quality-gate, sddlc-ai-crew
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

## Step 5: 质量门禁

```
[L] 核心检查:
  □ 代码已提交到远程仓库
  □ CI流水线绿色
  □ 无P0缺陷合入
  
[S] 附加检查:
  □ Code Review已完成
  □ 测试覆盖 >= 80%
  □ AI代码已做专项审查
  □ 每日站会记录
  
[R] 完整检查:
  □ 架构审查已通过（如触发）
  □ 安全审查已通过（如触发）
  □ AI代码审查清单已全部检查
  □ 技术债务已记录
  □ 提交信息规范
```

---

## Step 6: Sprint结束

```
Sprint 结束时检查:
  □ 所有Done任务满足Definition of Done
  □ Demo准备就绪
  □ 回顾会议记录改进项
  □ 未完成任务回到Backlog
  □ Sprint报告已生成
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
