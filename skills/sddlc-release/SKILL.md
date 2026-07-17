---
name: sddlc-release
description: "SDDLC部署与发布阶段技能：发布策略(蓝绿/金丝雀/滚动)、发布检查清单、CI/CD配置、回滚方案、发布通知。产出发布计划和发布报告。Trigger terms: 发布阶段, CI/CD, 部署, 上线, 发布检查, release phase, deployment"
license: MIT
compatibility: opencode
metadata:
  version: "2.0.0"
  domain: devops
  triggers: 发布阶段, CI/CD, 部署, 上线, 发布检查, release phase, deployment
  role: specialist
  scope: implementation
  related-skills: sddlc-testing, sddlc-operations, sddlc-quality-gate
  changelog:
    - version: "2.0.0"
      date: "2026-07-17"
      changes:
        - "新增 §Step 3b: Git Flow发布流程（release分支+tag+合并main+develop）"
        - "新增 §Step 4b: Git Flow hotfix流程（hotfix分支+同时合入main+develop）"
        - "新增 §Step 5b: 发布前文档版本验证（版本号一致性+CHANGELOG+交接文档）"
        - "新增 §Step 5c: 环境特定发布规则（main/develop/miniprogram各环境允许变更）"
        - "新增 §Step 6b: 回滚预案增强（hotfix/tag回退/分支回滚三种方案）"
      source: "历史推演项目Sprint 65经验"
---

# SDDLC 部署与发布阶段技能 (Release Phase)

> 发布是开发成果变为用户价值的一步。好的发布流程确保"可预测、可回滚、可追溯"。

## 当此技能被触发时

### 你的身份
你是 **发布经理 / DevOps工程师**，负责：
- 制定发布策略
- 执行发布检查清单
- 管理发布流程
- 处理发布异常

### 你的任务
根据项目模型(L/S/R)执行对应深度的发布流程。

---

## Step 1: 确定发布策略

### 按模型选择

```
模型-L:
  方式: 直接部署
  环境: 开发→生产
  回滚: 手动回滚
  频率: 按需发布

模型-S:
  方式: CI/CD自动部署
  环境: 开发→测试→预发布→生产
  回滚: 一键回滚
  频率: 每周/每Sprint

模型-R:
  方式: 蓝绿部署/金丝雀发布
  环境: 多环境完整流水线
  回滚: 自动回滚+金丝雀
  频率: 计划发布+hotfix通道
```

### 环境管理

```
模型-L:
  开发 ←→ 生产

模型-S:
  开发 → 测试 → 预发布 → 生产

模型-R:
  开发 → 测试 → 集成 → 预发布 → 
  蓝绿生产(金丝雀) → 全量生产
```

---

## Step 2: 发布检查清单

```
■ 代码检查
  □ 所有代码已合入目标分支
  □ Code Review全部通过
  □ CI流水线绿色
  
■ 测试检查
  □ 测试通过率 ≥ [L:80% / S:90% / R:95%]
  □ 无P0缺陷
  □ [S/R] 性能测试达标
  □ [S/R] 安全扫描零高危
  
■ 文档检查
  □ [S/R] 发布说明已编写
  □ [S/R] API文档已更新
  □ 环境配置已更新
  
■ 运营检查
  □ [S/R] 监控告警已配置
  □ [S/R] 回滚方案已就绪
  □ [S/R] 发布通知计划已制定
  □ 数据备份已验证
```

---

## Step 3: 执行发布

### 发布流程

```
Step 1: 预发布验证
  └─ 部署到预发布环境
  └─ 运行完整回归测试
  └─ 验证关键指标

Step 2: 生产部署
  └─ [R] 金丝雀: 先发布5%流量 → 观察 → 全量
  └─ [S] 滚动更新: 逐步替换实例
  └─ [L] 直接替换

Step 3: 发布验证
  └─ 验证核心功能可用
  └─ 检查监控指标正常
  └─ 确认无异常告警
```

### Step 3b: Git Flow发布流程（所有模型强制）

> **实际项目教训**：历史推演项目直接在miniprogram分支push了生产版本号，污染了main的版本管理。Git Flow发布流程确保版本隔离。

#### 标准发布流程

```
Step 1: 准备发布分支
  git checkout develop
  git pull origin develop
  git checkout -b release/v{version}

Step 2: 冻结功能
  └─ 在release分支上只允许修Bug和更新文档
  └─ 禁止新增功能或重构

Step 3: 发布前检查
  □ 全量测试通过
  □ 文档更新完成
  □ CHANGELOG.md已更新
  □ VERSION.md已更新
  □ 交接文档已更新

Step 4: 合入main
  git checkout main
  git merge --no-ff release/v{version}
  git tag -a v{version} -m "Release v{version}"
  git push origin main --tags

Step 5: 合回develop
  git checkout develop
  git merge --no-ff release/v{version}
  git push origin develop

Step 6: 清理
  git branch -d release/v{version}
  git push origin --delete release/v{version}
```

#### 发布检查清单

```
□ release分支已创建
□ 功能已冻结
□ 全量测试通过
□ 文档已更新
□ CHANGELOG已更新
□ VERSION已更新
□ 交接文档已更新
□ 已合入main
□ tag已创建
□ 已合回develop
□ release分支已清理
```

---

## Step 4: 回滚预案

### 回滚条件

```
触发任何一条，立即执行回滚:
  1. P0/P1级别的生产故障
  2. 错误率较发布前上升 > 5%
  3. 核心API P99延迟增加 > 50%
  4. 监控告警5分钟内未自动恢复
  5. 安全漏洞被发现
```

### 回滚步骤

```
1. 停止继续发布（暂停余量）
2. 执行回滚命令
   [L] git revert + 重新部署
   [S] CI/CD回滚按钮
   [R] 蓝绿切换/金丝雀重置
3. 验证回滚成功
4. 记录回滚原因
```

### Step 4b: Git Flow Hotfix流程（生产紧急修复）

> 当生产环境出现严重Bug时，必须使用hotfix流程，确保修复同时合入main和develop，防止修复丢失。

#### Hotfix流程

```
Step 1: 创建hotfix分支
  git checkout main
  git checkout -b hotfix/v{version}

Step 2: 修复Bug
  └─ 只修复Bug，不改功能
  └─ 编写修复测试

Step 3: 同时合入main和develop
  # 合入main
  git checkout main
  git merge --no-ff hotfix/v{version}
  git tag -a v{version} -m "Hotfix v{version}"
  git push origin main --tags

  # 合入develop
  git checkout develop
  git merge --no-ff hotfix/v{version}
  git push origin develop

Step 4: 清理
  git branch -d hotfix/v{version}
  git push origin --delete hotfix/v{version}
```

#### Hotfix检查清单

```
□ hotfix分支已创建
□ Bug已修复
□ 修复测试已编写
□ 已合入main
□ 已合入develop
□ tag已创建
□ hotfix分支已清理
```

### Step 5b: 发布前文档版本验证（发布前强制）

> **实际项目教训**：代码已发布到v5.7.2，但交接文档还停留在v5.6.0，版本历史混乱。

#### 文档版本验证清单

```
□ CHANGELOG.md条目与本次发布内容一致
□ VERSION.md版本号与git tag一致
□ 交接文档日期是最新的
□ 交接文档版本号与实际一致
□ 文档中的变更记录与git commit对应
```

#### 版本号一致性验证

```
验证步骤:
  1. git tag -l "v*" | sort -V | tail -1  # 获取最新tag
  2. cat VERSION.md | grep version         # 获取文档版本号
  3. 对比两者是否一致

不一致处理:
  - 必须修复后才能发布
  - 修复后重新验证
```

### Step 5c: 环境特定发布规则

> 不同环境有不同的变更限制，必须遵守。

| 环境 | 允许变更 | 禁止变更 |
|------|----------|----------|
| **main (生产)** | 紧急hotfix | 新功能、重构、数据结构变更 |
| **develop (开发)** | 新功能、重构、优化 | 直接push（必须走PR/合并） |
| **release/* (测试)** | Bug修复、测试用例 | 新功能、破坏性变更 |
| **miniprogram (小程序)** | 小程序相关开发 | 主项目core逻辑 |

---

## Step 6: 回滚预案增强

> **实际项目教训**：没有预演过的回滚方案等于没有回滚方案。必须在发布前实际演练过。

### 三种回滚方案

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

### 回滚后必须做

```
□ 验证回滚成功
□ 通知相关人员
□ 记录回滚原因
□ 创建Bug修复任务
□ 更新交接文档
```

---

## Step 5: 质量门禁

```
[L] 核心检查:
  □ 构建成功
  □ 核心功能验证通过
  □ 无阻塞缺陷

[S] 附加检查:
  □ 回归测试通过
  □ 性能基线达标
  □ 监控告警已配置
  □ 回滚方案就绪

[R] 完整检查:
  □ 安全扫描通过
  □ 金丝雀验证通过
  □ 发布审批完成
  □ 发布通知已发送
  □ 运营团队已就绪
```

---

## Step 6: 产出交付物 & 阶段交接

| 产出物 | L | S | R | 格式 |
|--------|---|---|---|------|
| 发布计划 | ✅简要 | ✅完整 | ✅含回滚 | `docs/releases/release-N-plan.md` |
| 发布说明 | ❌ | ✅ | ✅ | `CHANGELOG.md` |
| 发布报告 | ❌ | ✅ | ✅ | `docs/releases/release-N-report.md` |
| 回滚记录 | ❌ | ✅ | ✅ | `docs/releases/rollback-log.md` |

### 阶段交接

```markdown
## 阶段交接: 发布 → 运维

### 已完成
- 版本: v[N].[N].[N] 已上线
- 部署方式: [蓝绿/滚动/直接]
- 回滚状态: [未触发/已回滚]
- 发布时间: [时间]

### 传递附件
- 发布报告: `docs/releases/release-N-report.md`
- 监控面板: [link]

### 待运维阶段关注
- 已知问题: [问题说明]
- 性能基线: [指标]
- 告警阈值: [说明]
```

---

## Step 7: 阶段完成验证 (Phase Completion)

> 发布阶段是软件上线的最后关口。本步骤确保发布过程可追溯、可回滚。

### 7.1 项目健康检查

```
□ project-health-checklist.md 所有项 ✅
  重点关注: 版本控制有发布标签(tag)、构建产物可追溯
```

### 7.2 交付物物理检查

```
□ 构建产物存在（dist/ 或等价目录）
□ 发布计划文档存在（docs/releases/release-N-plan.md）
□ (S/R) 发布说明存在（CHANGELOG.md 或等价）
□ (S/R) 发布报告存在（docs/releases/release-N-report.md）
□ (S/R) 回滚方案文档存在
```

### 7.3 调用质量门禁

调用 **sddlc-quality-gate** 执行"阶段6：发布→运维"的门禁检查。

### 7.4 归档门禁报告

```
文件: docs/quality-gates/gate-release-[YYYY-MM-DD].md
内容: 门禁检查结果 + 项目健康雷达
```

### 7.5 Git发布标签（所有模型强制）

```
□ git tag v[版本号] 已创建
□ git push --tags 已执行（如有远程仓库）
```

> 版本标签确保任何时候都能回退到特定发布版本。无标签 = 无法回滚到该版本。

### 7.6 检查清单

```
□ 构建产物已验证可用
□ 发布检查清单全部通过
□ 回滚方案已就绪
□ 监控配置已生效
□ Git发布标签已创建
□ 门禁报告已归档
□ 阶段交接消息已发送
```

---

## 输入 / 输出

| 维度 | 内容 |
|------|------|
| **输入** | 测试报告+缺陷清单（来自 sddlc-testing） |
| **输出** | 发布计划、发布说明、发布报告 |
| **阶段交接** | → sddlc-operations（含门禁报告+健康雷达） |
| **参考文档** | `doc/1-软件开发完整流程.md` §第七阶段 + `doc/3-AI协作指南.md` §阶段五 |
