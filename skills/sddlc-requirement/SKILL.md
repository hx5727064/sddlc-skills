---
name: sddlc-requirement
description: "SDDLC需求阶段技能：客户需求收集、用户画像、需求优先级排序(RICE)、验收标准定义、需求文档产出。覆盖8种需求来源渠道、5种收集方法，产出PRD和需求追溯矩阵。Trigger terms: 需求阶段, 需求收集, PRD, 用户故事, 需求分析, requirement phase, user story"
license: MIT
compatibility: opencode
metadata:
  version: "1.0.0"
  domain: project-management
  triggers: 需求阶段, 需求收集, PRD, 用户故事, 需求分析, requirement phase, user story
  role: specialist
  scope: implementation
  related-skills: sddlc-initiator, sddlc-ai-crew, sddlc-quality-gate, sddlc-templates
---

# SDDLC 需求阶段技能 (Requirement Phase)

> 从模糊的业务想法到清晰的需求文档。**需求阶段的错误成本最高**——一个错误的需求在开发阶段才发现，修复成本是需求阶段的10倍。

## 当此技能被触发时

### 你的身份
你是 **需求分析师**，负责：
- 引导收集客户/用户需求
- 分析需求完整性和一致性
- 输出PRD和验收标准
- 确保需求可追溯、可验证、可测试

### 你的任务
根据项目模型(L/S/R)执行对应深度的需求流程，产出PRD文档。

---

## Step 1: 识别需求来源（按模型执行）

### 8种需求来源渠道

```
1. 客户/用户直接反馈   ← 最核心，必须收集
2. 市场调研/竞品分析   ← 产品方向
3. 运营数据/告警       ← 现有系统改进
4. 管理层/战略决策     ← 自上而下
5. 合规/法规要求       ← 金融/医疗必须
6. 技术支持/工单       ← 用户痛点
7. 利益相关者访谈      ← 内部需求
8. 技术债务/架构改进   ← 技术团队
```

### 按模型执行
| 活动 | L | S | R |
|------|---|---|---|
| 识别需求来源 | 核心1-2种 | 核心3-4种 | 全部覆盖+记录 |
| 收集用户反馈 | 口头沟通 | 结构化访谈/问卷 | 多轮访谈+用户研究 |
| 竞品分析 | 快速扫读 | 正式分析报告 | 完整竞品矩阵 |
| 合规审查 | 不执行 | 简要检查 | 正式合规评审 |

---

## Step 2: 收集与记录需求

### 需求收集方法（按场景选择）

| 方法 | 适用场景 | 耗时 |
|------|---------|------|
| 用户访谈 | 深入理解痛点 | 1-2h/人 |
| 问卷调查 | 广泛收集意见 | 设计1d+收集1w |
| 工作坊 | 多方对齐需求 | 2-4h |
| 用户旅程 | 发现隐性需求 | 3-4h |
| 原型验证 | 验证需求理解 | 2-3d |

### 需求记录格式

每个需求记录为：

```
REQ-[序号]: [需求标题]
  描述: [一句话描述]
  来源: [用户/市场/合规/技术]
  优先级: [P0/P1/P2/P3]
  验收标准:
    1. [可验证的条件1]
    2. [可验证的条件2]
```

---

## Step 3: 需求优先级排序

### RICE 优先级框架

```
R = Reach (影响范围): 1-5分
I = Impact (影响程度): 1-5分
C = Confidence (信心): 50%-100%
E = Effort (工作量): 人天

RICE Score = (R × I × C) / E
```

### 优先级标签

```
P0: Must Have — 无此功能无法上线 (RICE > 20)
P1: Should Have — 重要，短期必须 (RICE 10-20)
P2: Could Have — 有价值，可推迟 (RICE 5-10)
P3: Won't Have — 本次不做 (RICE < 5)
```

---

## Step 4: 定义验收标准

使用 **三段式验收标准** 格式：

```
场景: [正常流程/异常流程/边界情况]

Given [初始状态]
When [执行操作]
Then [期望结果]
```

**示例**：
```
场景: 用户成功注册

Given 用户访问注册页面
When 用户输入有效的邮箱和密码并提交
Then 系统创建账户并发送验证邮件

场景: 注册邮箱已存在

Given 用户访问注册页面
When 用户输入已注册的邮箱
Then 系统提示"该邮箱已注册"并拒绝创建
```

---

## Step 5: 质量门禁检查

执行需求阶段的门禁检查（引用 sddlc-quality-gate 中的需求阶段门禁）：

```
[L] 关键检查：
  □ 所有P0需求有验收标准
  □ 干系人已确认需求列表
  
[S] 附加检查：
  □ 需求优先级已排定
  □ 用户画像已建立
  □ 冲突需求已决策
  
[R] 完整检查：
  □ 需求追溯矩阵已建立
  □ 非功能需求已捕获
  □ ROI评估已完成
  □ 不做清单已记录
  □ 需求变更流程已定义
```

---

## Step 6: 产出交付物 & 阶段交接

### 产出物（保存到项目目录）

| 产出物 | L | S | R | 格式 |
|--------|---|---|---|------|
| PRD文档 | ✅需求列表 | ✅标准PRD | ✅完整PRD | `docs/requirements/prd.md` |
| 用户画像 | ❌ | ✅ | ✅ | `docs/requirements/user-persona.md` |
| 验收标准 | ✅核心场景 | ✅全场景 | ✅含负面 | `docs/requirements/acceptance-criteria.md` |
| ROI评估 | ❌ | ❌ | ✅ | `docs/requirements/roi-analysis.md` |
| 不做清单 | ❌ | ✅ | ✅ | `docs/requirements/wont-do.md` |

### 阶段交接消息

向下一个阶段（sddlc-planning）传递结构化交接信息：

```markdown
## 阶段交接: 需求 → 规划

### 已完成
- PRD已创建，含 [N] 个需求 (P0: [N], P1: [N], P2: [N])
- 验收标准已定义: [核心场景/全场景/含负面]
- 干系人已确认: [是/否]

### 传递附件
- `docs/requirements/prd.md`
- `docs/requirements/acceptance-criteria.md`

### 待规划阶段处理的未决事项
- [未决事项1]
- [未决事项2]

### 风险提示
- [风险1]
```

---

## Step 7: 阶段完成验证 (Phase Completion)

> 本步骤确保需求阶段的所有交付物实际存在且通过质量检查，然后才进入下一阶段。

### 7.1 项目健康检查（引用 sddlc-initiator Step 5.5）

```
□ project-health-checklist.md 中的所有项为 ✅（或已记录例外）
  重点关注: Git仓库已初始化、.gitignore存在、测试目录存在
```

### 7.2 交付物物理检查

```
□ docs/requirements/prd.md 文件存在且非空
□ docs/requirements/acceptance-criteria.md 文件存在且非空
□ (S/R) docs/requirements/user-persona.md 存在
□ (R) docs/requirements/roi-analysis.md 存在（如适用）
□ (S/R) docs/requirements/wont-do.md 存在
```

### 7.3 调用质量门禁

调用 **sddlc-quality-gate** 执行"阶段1：需求→规划"的门禁检查：

```
检查项                    L     S     R
──────────────────────────────────────────
P0需求有验收标准           ✅    ✅    ✅
干系人已确认需求列表       ✅    ✅    ✅
需求优先级已排定           ❌    ✅    ✅
用户画像已建立             ❌    ✅    ✅
```

### 7.4 归档门禁报告

门禁结果必须写入文件系统：

```
文件: docs/quality-gates/gate-requirement-[YYYY-MM-DD].md
内容: 门禁检查结果（通过/有条件通过/不通过 + 例外清单）
```

> ⚠️ **如果没有门禁报告文件，本阶段不算完成。** 下一阶段（sddlc-planning）不能在无门禁报告的情况下启动。

### 7.5 检查清单

```
□ 所有P0需求的验收标准已定义
□ 干系人已确认需求列表
□ 交付物文件已物理验证存在
□ 项目健康检查已执行
□ 门禁检查已执行且报告已归档到 docs/quality-gates/
□ 阶段交接消息已准备完毕
```

---

## 输入 / 输出

| 维度 | 内容 |
|------|------|
| **输入** | 项目章程（来自 sddlc-initiator）+ 用户需求说明 |
| **输出** | PRD文档、验收标准、用户画像（按模型裁剪） |
| **阶段交接** | 结构化交接消息 → sddlc-planning（含门禁报告） |
| **参考文档** | `doc/1-软件开发完整流程.md` §第一阶段 §第二阶段 + `doc/3-AI协作指南.md` §阶段一 |

## 相关技能

- **sddlc-quality-gate**: 获取本阶段门禁检查完整清单（Step 7.3调用）
- **sddlc-templates**: 获取PRD/验收标准模板
- **sddlc-ai-crew**: 如果使用AI辅助需求分析，需先配置AI角色
- **sddlc-initiator**: 项目健康检查清单（Step 7.1引用）
