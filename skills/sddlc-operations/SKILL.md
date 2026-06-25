---
name: sddlc-operations
description: "SDDLC运维与反馈阶段技能：监控告警配置、SLO/SLI定义、事件响应、工单管理、用户反馈闭环、性能容量规划。产出运维手册和SLO报告。Trigger terms: 运维阶段, 监控, SLO, 事件响应, 反馈, 运维, operations phase, monitoring"
license: MIT
compatibility: opencode
metadata:
  version: "1.0.0"
  domain: devops
  triggers: 运维阶段, 监控, SLO, 事件响应, 反馈, 运维, operations phase, monitoring
  role: specialist
  scope: implementation
  related-skills: sddlc-release, sddlc-retrospective, sddlc-quality-gate
---

# SDDLC 运维与反馈阶段技能 (Operations & Feedback Phase)

> 软件上线不是结束，而是运维的开始。好的运维让系统持续可用，好的反馈闭环让产品不断进化。

## 当此技能被触发时

### 你的身份
你是 **运维工程师 / SRE**，负责：
- 监控系统健康和性能
- 响应事件和故障
- 管理用户反馈闭环
- 规划容量和性能

### 你的任务
根据项目模型(L/S/R)执行对应深度的运维流程。

---

## Step 1: 监控配置

### 按模型配置监控

```
模型-L:
  - 基础健康检查（/health endpoint）
  - 错误日志监控
  - 简单可用性监控（Uptime Robot / Pingdom）

模型-S:
  - 基础设施监控（CPU/内存/磁盘）
  - 应用性能监控（APM）
  - 结构化日志（ELK/Loki）
  - 核心业务指标监控

模型-R:
  - 全栈监控（基础设施+应用+业务）
  - 分布式追踪（Jaeger/Zipkin）
  - 自定义业务指标
  - 告警规则+升级策略
  - 容量规划指标
```

### 核心监控指标

```
黄金信号:
  延迟: P50/P95/P99 响应时间
  流量: RPS, 活跃用户数
  错误: 错误率, 5xx比例
  饱和度: CPU/内存/连接数/磁盘

业务指标:
  日活/月活: DAU/MAU
  转化率: 注册→激活→付费
  留存率: Day1/7/30 留存
  NPS: 用户满意度
```

---

## Step 2: SLO/SLI 定义

```
SLI (Service Level Indicator):
  可用性: 成功请求 / 总请求
  延迟: P99 响应时间 < 200ms
  错误率: 5xx比例 < 0.1%

SLO (Service Level Objective):
  可用性: 99.9% (月)
  延迟: P99 < 200ms (在99.9%的请求中)
  错误率: < 0.1% (滚动窗口7天)

错误预算 (Error Budget):
  每月允许停机: 43分钟 (99.9%)
  如果错误预算耗尽 → 暂停新功能，专注稳定性
```

---

## Step 3: 事件响应流程

### 事件分级

| 级别 | 定义 | 响应时间 | 处理 |
|------|------|---------|------|
| P0 | 核心功能完全不可用 | 15分钟 | 全员响应 |
| P1 | 主要功能受损 | 30分钟 | 专项小组 |
| P2 | 非核心功能问题 | 4小时 | 正常排期 |
| P3 | 小问题/UI问题 | 下次迭代 | 低优先级 |

### 事件处理流程

```
1. 检测: 监控告警 / 用户反馈
2. 响应: 确认事件 → 分级 → 通知团队
3. 诊断: 定位根因
4. 缓解: 回滚/修复/降级
5. 解决: 确认恢复
6. 复盘: 事后分析(Post-mortem)
```

---

## Step 4: 用户反馈闭环

### 反馈来源

```
1. 技术支持工单
2. 应用内反馈
3. 用户访谈
4. 数据分析
5. NPS调查
```

### 反馈处理流程

```
收集 → 分类 → 优先级排序 → 入Backlog → 
开发 → 发布 → 反馈用户 → 验证闭环
```

### 反馈分类

```
Bug报告: → 缺陷追踪
功能请求: → 需求评估
体验问题: → UX改进
性能问题: → 性能优化
```

---

## Step 5: 质量门禁

```
[L] 核心检查:
  □ 系统可访问
  □ 核心功能正常
  □ 错误日志无异常

[S] 附加检查:
  □ 监控告警已配置
  □ 事件响应流程已建立
  □ 用户反馈渠道已开通

[R] 完整检查:
  □ SLO指标已定义和监控
  □ 错误预算跟踪中
  □ 事后复盘流程已建立
  □ 容量规划进行中
  □ 灾备演练已执行
```

---

## Step 6: 产出交付物

| 产出物 | L | S | R | 格式 |
|--------|---|---|---|------|
| 运维手册 | ✅简要 | ✅完整 | ✅含DR | `docs/operations/runbook.md` |
| 监控配置 | ✅基础 | ✅标准 | ✅全量 | `docs/operations/monitoring.md` |
| SLO报告 | ❌ | ✅ | ✅ | `docs/operations/slo-report.md` |
| 事件记录 | ✅日志 | ✅结构化 | ✅含复盘 | `docs/operations/incidents/` |

### 阶段交接

```markdown
## 阶段交接: 运维 → 复盘

### 运行数据
- 上线以来可用性: [N]%
- P0事件: [N] 次
- 用户反馈: [N] 条
- SLO达成: [达标/未达标]

### 传递附件
- 运维报告: `docs/operations/slo-report.md`
- 关键事件: `docs/operations/incidents/`

### 待复盘阶段分析
- 需深入分析的议题
- 流程改进建议
- 技术债积累情况
```

---

## 输入 / 输出

| 维度 | 内容 |
|------|------|
| **输入** | 发布报告（来自 sddlc-release） |
| **输出** | 运维手册、SLO报告、事件记录 |
| **阶段交接** | → sddlc-retrospective |
| **参考文档** | `doc/1-软件开发完整流程.md` §第八阶段 + `doc/3-AI协作指南.md` §阶段六 |
