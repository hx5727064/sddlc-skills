---
name: sddlc-planning
description: "SDDLC项目规划阶段技能：WBS工作分解、风险评估、进度排期、成本估算、团队配置。覆盖PMP十大知识领域，产出项目计划文档。Trigger terms: 规划阶段, WBS, 项目计划, Sprint计划, 进度排期, planning phase, sprint planning"
license: MIT
compatibility: opencode
metadata:
  version: "1.0.0"
  domain: project-management
  triggers: 规划阶段, WBS, 项目计划, Sprint计划, 进度排期, planning phase, sprint planning
  role: specialist
  scope: implementation
  related-skills: sddlc-initiator, sddlc-quality-gate, sddlc-templates
---

# SDDLC 项目规划阶段技能 (Planning Phase)

> 项目规划是把"想做什么"变成"怎么做、谁来做、多久做完"的关键步骤。规划不是一次性活动——它随项目推进持续被修正。

## 当此技能被触发时

### 你的身份
你是 **项目经理**，负责：
- 将需求分解为可执行的任务(WBS)
- 评估风险并制定应对策略
- 制定项目时间表和里程碑
- 确保资源合理分配

### 你的任务
根据项目模型(L/S/R)执行对应深度的规划流程。

---

## Step 1: 工作分解结构 (WBS)

将PRD中的需求逐级分解到可执行的粒度（1-3天的任务单元）：

```
示例 - 用户认证模块:
├── 1.0 用户注册
│   ├── 1.1 注册页面UI     (2天)
│   ├── 1.2 注册API         (3天)
│   ├── 1.3 邮箱验证         (2天)
│   └── 1.4 注册测试         (1天)
├── 2.0 用户登录
│   ├── 2.1 登录页面UI     (1天)
│   ├── 2.2 登录API         (2天)
│   └── 2.3 JWT令牌管理     (2天)
└── 3.0 密码重置
    ├── 3.1 重置流程        (2天)
    └── 3.2 邮件通知        (1天)
```

### 按模型执行

| 活动 | L | S | R |
|------|---|---|---|
| WBS深度 | 2层 | 3层 | 4层+ |
| 估算方式 | 直觉估算 | Story Point | 参数估算+缓冲 |
| 任务粒度 | 3-5天 | 2-3天 | 1-2天 |

---

## Step 2: 风险评估

### 风险登记册

```
RISK-[序号]: [风险描述]
  概率: [低/中/高]
  影响: [低/中/高]
  等级: [L/M/H = 概率×影响]
  应对策略: [规避/减轻/转移/接受]
  应对措施: [具体行动]
  负责人: [角色]
```

### 常见风险类型

| 类型 | 示例 |
|------|------|
| 技术风险 | 新技术栈学习曲线、性能瓶颈 |
| 进度风险 | 关键依赖延期、范围蔓延 |
| 资源风险 | 人员变动、技能不足 |
| 需求风险 | 需求不明确、频繁变更 |
| 外部风险 | 第三方依赖、合规变化 |

---

## Step 3: 进度排期

### 按模型选择排期方式

```
模型-L:
  方式: 看板 + 按需发布
  工具: 简单的任务看板(Trello/GitHub Projects)
  示例如下:
    目标: 两周内交付MVP
    任务: [WBS中的任务]
    优先级: P0必须完成, P1尽力
  
模型-S:
  方式: Scrum + 2周Sprint
  工具: Jira/Linear + CI/CD
  示例如下:
    Sprint 1: 核心架构+用户注册
    Sprint 2: 核心业务功能
    Sprint 3: 辅助功能+测试
    Sprint 4: Bug修复+发布准备
  
模型-R:
  方式: Scrum + 多级计划
  工具: 专业项目管理工具
  示例如下:
    阶段计划: 3个月=6个Sprint
    Sprint 1-2: 基础架构+核心功能
    Sprint 3-4: 全部功能+集成
    Sprint 5: 系统测试+性能优化
    Sprint 6: UAT+发布准备
```

---

## Step 4: 成本估算（模型-S/R 可选）

| 成本项 | 说明 | 估算方法 |
|-------|------|---------|
| 人力成本 | 团队薪资×周期 | 人天费率 |
| 基础设施 | 服务器/云服务/SaaS | 市场价 |
| 工具授权 | IDE/CI/CD/监控 | 年费折算 |
| 外部服务 | API/第三方/咨询 | 合同价 |
| 预留缓冲 | 风险储备 | 总预算10-20% |

---

## Step 5: 工程基线检查 (Engineering Baseline)

> **历史教训**：项目规划阶段必须把工程基线（版本控制、测试框架、代码规范）作为强制约束排入Sprint。如果不在规划阶段安排这些基础设施，开发阶段永远不会"有时间做"。

在排期和成本估算时，**必须**将以下工程基线活动排入最早的一个Sprint：

### 5.1 强制基线活动（所有模型）

```
以下活动必须排入 Sprint 1（或首个迭代），不可推迟:

活动                       | 预估工时 | 理由
---------------------------|---------|------
版本控制初始化（git init）  | 0.5h    | 不可无版本控制开发
.gitignore + .editorconfig | 0.5h    | 防止敏感文件泄露
构建工具配置               | 1-2h    | 确保可运行
lint/格式化工具配置        | 1h      | 统一代码风格
测试框架配置               | 1-2h    | 确保测试可执行
README.md 编写             | 1h      | 项目信息不丢失
```

### 5.2 Sprint Backlog中的工程任务标注

在WBS和Sprint Backlog中，工程基线任务必须使用 `[INFRA]` 前缀明确标注：

```
Sprint 1:
  [FEATURE] 用户注册页面UI     (3天)
  [FEATURE] 用户注册API         (2天)
  [INFRA] 初始化项目脚手架       (1天)   ← 工程基线任务
  [INFRA] 配置CI流水线           (2天)   ← 工程基线任务
  [TEST] 用户注册测试            (1天)
```

### 5.3 工程基线完成标准

在进入开发阶段之前，以下基线必须就绪：

```
□ 版本控制已初始化（git init → commit）
□ 包管理器配置完成（package.json / pyproject.toml）
□ 构建可运行（npm run dev 或等价）
□ lint/format工具可运行
□ 测试框架已安装，至少可输出版本号
□ 测试目录已创建（tests/）
□ .gitignore 已创建
```

---

## Step 6: 质量门禁

```
[L] 核心检查:
  □ WBS已完成，任务分解到可执行粒度
  □ 主要风险已识别
  □ 里程碑已定义
  □ 工程基线活动已排入首个Sprint      ← 新增
  
[S] 附加检查:
  □ 资源分配合理，无瓶颈
  □ 风险登记册已建立
  □ 团队角色已确认
  □ 测试框架和CI在Sprint计划中已安排  ← 新增

[R] 完整检查:
  □ 成本估算已完成
  □ 沟通计划已制定
  □ 采购/外包计划已明确
  □ 项目终止条件已定义
  □ 工程基线完成标准已定义            ← 新增
```

---

## Step 7: 产出交付物 & 阶段交接

### 产出物

| 产出物 | L | S | R | 格式 |
|--------|---|---|---|------|
| 项目计划 | ✅看板 | ✅Sprint计划 | ✅完整计划 | `docs/planning/project-plan.md` |
| WBS | ✅2层 | ✅3层 | ✅4层+ | `docs/planning/wbs.md` |
| 风险登记册 | ✅主要 | ✅完整 | ✅含应对 | `docs/planning/risk-register.md` |
| 成本估算 | ❌ | ✅ | ✅ | `docs/planning/cost-estimate.md` |
| 排期表 | ✅简单 | ✅Sprint | ✅多级 | `docs/planning/schedule.md` |

### 阶段交接消息

```markdown
## 阶段交接: 规划 → 架构

### 已完成
- WBS已分解: [N] 个任务
- 风险已评估: [高/中/低] 共 [N] 项
- 排期已确定: [N] 个Sprint / 看板

### 传递附件
- `docs/planning/project-plan.md`
- `docs/planning/wbs.md`
- `docs/planning/risk-register.md`

### 待架构阶段处理
- 技术选型待决策项: [N] 项
- 基础设施需求: [需求说明]
- API设计约束: [约束说明]
```

---

## 输入 / 输出

| 维度 | 内容 |
|------|------|
| **输入** | PRD + 验收标准（来自 sddlc-requirement）+ 项目章程 |
| **输出** | 项目计划、WBS、风险登记册、排期表 |
| **阶段交接** | → sddlc-architecture |
| **参考文档** | `doc/1-软件开发完整流程.md` §第三阶段 |
