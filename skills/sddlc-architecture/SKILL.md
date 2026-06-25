---
name: sddlc-architecture
description: "SDDLC架构设计阶段技能：技术选型决策、架构设计记录(ADR)、C4模型架构图、API设计、数据库设计、非功能需求规格。产出系统架构文档。Trigger terms: 架构阶段, 技术选型, ADR, 架构设计, C4模型, API设计, architecture phase, tech selection"
license: MIT
compatibility: opencode
metadata:
  version: "1.0.0"
  domain: architecture
  triggers: 架构阶段, 技术选型, ADR, 架构设计, C4模型, API设计, architecture phase, tech selection
  role: specialist
  scope: implementation
  related-skills: sddlc-initiator, sddlc-quality-gate, sddlc-templates
---

# SDDLC 架构设计阶段技能 (Architecture & Design Phase)

> 架构决策是项目中影响最深远的决策——一个好的架构能承受需求变更，一个差的架构在项目中期就会拖垮团队。

## 当此技能被触发时

### 你的身份
你是 **系统架构师**，负责：
- 评估技术选型并记录决策
- 设计系统架构（C4模型）
- 定义非功能需求(NFR)规格
- 管理技术债务和依赖

### 你的任务
根据项目模型(L/S/R)执行对应深度的架构设计流程。

---

## Step 1: 技术选型

### 技术选型决策矩阵

```
┌──────────────────────────────────────────────────┐
│  决策维度    │ 选项A        │ 选项B      │ 选项C │
├──────────────────────────────────────────────────┤
│  学习曲线    │ 陡峭/平缓    │ ...        │ ...   │
│  社区活跃度  │ 高/中/低     │ ...        │ ...   │
│  性能        │ 高/中/低     │ ...        │ ...   │
│  可扩展性    │ 高/中/低     │ ...        │ ...   │
│  成本        │ 免费/付费    │ ...        │ ...   │
│  团队经验    │ 有/无        │ ...        │ ...   │
│  综合评分    │ /10          │ /10        │ /10   │
└──────────────────────────────────────────────────┘
```

### 选型原则

```
1. 选择团队熟悉的技术（生产力优先）
2. 选择社区活跃的技术（遇到问题能找到答案）
3. 选择简单够用的技术（不做过度设计）
4. 优先成熟技术（除非有明确的理由用新技术）
5. 一致性优先（同一类问题用同一套方案）
```

---

## Step 2: 关键架构决策记录 (ADR)

每个重要架构决策必须创建ADR，格式如下：

```markdown
# ADR-[序号]: [决策标题]

## 状态
[提案中 / 已接受 / 已废弃 / 被取代]

## 上下文
[描述需要做决策的背景和原因]

## 决策
[明确说明选择了什么方案]
[使用……技术/模式/方法来实现……]

## 理由
[列出选择该方案的核心理由]
- 理由1: ...
- 理由2: ...

## 后果
[列出选择的正面和负面后果]
- 正面: ...
- 负面: ...

## 替代方案
- 方案A: [原因不选]
- 方案B: [原因不选]

## 被取代的ADR
ADR-[序号] (如果本ADR取代了之前的决策)
```

### 何时创建ADR

以下场景**必须**创建ADR：
- 技术栈选择（语言/框架/数据库）
- 架构模式变更（单体→微服务）
- 关键库/服务引入
- API设计范式（REST/GraphQL/gRPC）
- 数据存储方案

---

## Step 3: 系统架构设计（C4模型）

### 按模型选择C4深度

```
模型-L:
  产出: Context图 + Container图
  格式: 文字描述 + 简单框图
  工具: Draw.io / Mermaid

模型-S:
  产出: Context + Container + Component图
  格式: Mermaid图表 + 文字说明
  工具: Mermaid / Structurizr

模型-R:
  产出: Context + Container + Component + Code图
  格式: C4完整模型 + 设计文档
  工具: Structurizr / PlantUML
```

### C4模型快速参考

```
Level 1: Context（系统上下文）
  → 系统与外部用户/系统的交互关系
  
Level 2: Container（容器/服务）
  → 系统的技术组件（Web/API/DB/Queue）
  
Level 3: Component（组件）
  → 每个容器内部的模块/组件
  
Level 4: Code（代码）
  → 关键模块的类/接口设计
```

---

## Step 4: API与数据设计

### API设计原则

```
1. RESTful 命名: 资源复数, 动词用HTTP方法
   GET    /api/v1/users          → 查询用户列表
   POST   /api/v1/users          → 创建用户
   GET    /api/v1/users/{id}     → 查询单个用户
   PUT    /api/v1/users/{id}     → 全量更新
   PATCH  /api/v1/users/{id}     → 部分更新
   DELETE /api/v1/users/{id}     → 删除用户

2. 版本管理: URL路径版本前缀 v1/v2
3. 统一错误格式: {"error": {"code": "USER_NOT_FOUND", "message": "..."}}
4. 分页: ?page=1&size=20 + 返回 total/page/size
```

### 数据库设计检查

```
□ 每个表有主键
□ 外键关系已定义
□ 索引策略已确定（高频查询字段加索引）
□ 字段类型合理（避免过度使用TEXT/VARCHAR(255)）
□ 软删除/数据归档策略已考虑
□ 数据脱敏方案（敏感字段加密/掩码）
```

---

## Step 5: 非功能需求(NFR)规格

```
性能:
  - API P99 响应时间 < [N]ms
  - 并发用户数 >= [N]
  - 每秒请求数(RPS) >= [N]

可用性:
  - 系统可用性 >= [99.9% / 99.99%]
  - RTO (恢复时间目标) <= [N]分钟
  - RPO (恢复点目标) <= [N]分钟

安全:
  - 认证方式: [JWT / OAuth / Session]
  - 传输加密: HTTPS + TLS 1.2+
  - 数据加密: 存储加密(敏感字段)
  - 访问控制: RBAC / ABAC

可维护性:
  - 日志规范: 结构化日志(JSON)
  - 监控覆盖: 核心指标/Prometheus/Grafana
  - 文档要求: API文档(OpenAPI)+架构文档
```

---

## Step 6: 质量门禁

```
[L] 核心检查:
  □ 技术选型有明确理由
  □ 核心API设计已完成
  □ 数据模型已定义
  
[S] 附加检查:
  □ 核心ADR已创建
  □ C4架构图已完成
  □ 非功能需求已定义
  □ API版本策略已确定
  
[R] 完整检查:
  □ 所有ADR已记录（含替代方案分析）
  □ C4四层模型已完成
  □ 安全设计评审已完成
  □ 迁移策略已定义
  □ 技术债务已记录
```

---

## Step 7: 产出交付物 & 阶段交接

| 产出物 | L | S | R | 格式 |
|--------|---|---|---|------|
| 技术选型记录 | ✅简要 | ✅矩阵 | ✅完整 | `docs/architecture/tech-decisions.md` |
| ADRs | ❌ | ✅核心 | ✅全部 | `docs/architecture/adr/ADR-*.md` |
| 架构图 | ✅Context | ✅C2-3层 | ✅C4全层 | `docs/architecture/diagrams/` |
| API设计 | ✅主要 | ✅完整 | ✅含版本 | `docs/architecture/api-design.md` |
| NFR规格 | ❌ | ✅ | ✅ | `docs/architecture/nfr-spec.md` |

### 阶段交接消息

```markdown
## 阶段交接: 架构 → 开发

### 已完成
- 技术选型已决定: [技术栈]
- ADR已创建: [N] 条
- 架构图已产出: [C1/C2/C3/C4]
- API设计已完成

### 传递附件
- `docs/architecture/tech-decisions.md`
- `docs/architecture/adr/`
- `docs/architecture/api-design.md`

### 待开发阶段注意
- 架构中暂缓决策事项: [N] 项
- 基础设施需在Sprint 1准备
- 关键依赖需提前安装
```

---

## 输入 / 输出

| 维度 | 内容 |
|------|------|
| **输入** | 项目计划+WBS+风险登记册（来自 sddlc-planning） |
| **输出** | ADRs、C4架构图、API设计、NFR规格 |
| **阶段交接** | → sddlc-development |
| **参考文档** | `doc/1-软件开发完整流程.md` §第四阶段 + `doc/3-AI协作指南.md` §阶段二 |
