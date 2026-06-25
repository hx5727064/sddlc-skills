# SDDLC 运维参考 — SLO定义与事件响应

## 黄金信号指标速查
| 指标 | 说明 | 单位 |
|------|------|------|
| 延迟(Latency) | 请求响应时间 | ms (P50/P95/P99) |
| 流量(Traffic) | 请求速率 | RPS |
| 错误(Errors) | 错误请求比例 | % (5xx/4xx) |
| 饱和度(Saturation) | 资源使用率 | % (CPU/MEM/DISK) |

## SLO/SLI/错误预算定义模板
```yaml
service: 工时记录系统

slis:
  availability:
    good_events: 成功请求(2xx)
    total_events: 总请求
    target: 99.9%

  latency:
    good_events: P99 < 200ms
    total_events: 所有请求
    target: 99.9%

slo:
  availability: 99.9%（月）
  latency_p99: 200ms（在99.9%的请求中）
  error_rate: < 0.1%（7天滚动窗口）

error_budget:
  monthly_allowance: 43分钟（99.9%可用性）
  current_consumption: 12分钟
  remaining: 31分钟
  exhausted_action: 暂停新功能，专注稳定性
```

## 事件分级速查
| 级别 | 定义 | 响应时间 | 通知范围 |
|------|------|---------|---------|
| P0 | 核心功能完全不可用 | 15分钟 | 全员 |
| P1 | 主要功能受损 | 30分钟 | 专项小组 |
| P2 | 非核心功能问题 | 4小时 | 团队内部 |
| P3 | 小问题/UI | 下次迭代 | 低优先级 |
