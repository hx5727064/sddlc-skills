#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SDDLC CLI v1.0 — 软件开发全流程工具
=====================================
零外部依赖，纯Python标准库实现。
支持: 项目评估/模型选择/AI角色配置/门禁检查/模板输出

使用方式:
  python sddlc-cli.py              # 交互式菜单
  python sddlc-cli.py init         # 直接启动项目评估
  python sddlc-cli.py init --json  # 输出JSON格式
  python sddlc-cli.py gate --phase requirement
  python sddlc-cli.py templates list
"""

import json
import sys
import os
from datetime import datetime
from dataclasses import dataclass, field, asdict
from typing import Optional

# ──────────────────────────────────────────────
# 常量/数据
# ──────────────────────────────────────────────

PROJECT_TYPES = [
    ("1", "内部工具 (Internal Tool)"),
    ("2", "自研产品 (Self-owned Product)"),
    ("3", "客户交付 (Client Delivery)"),
    ("4", "合规/安全敏感 (Compliance/Security)"),
]

RISK_LEVELS = [("1", "低 (Low)"), ("2", "中 (Medium)"), ("3", "高 (High)")]

AI_EXPERIENCE = [
    ("1", "新手 — 没用过AI辅助开发"),
    ("2", "有一定经验 — 用过AI生成代码"),
    ("3", "成熟AI团队 — AI深度融入流程"),
]

MODELS = {"L": "模型-L (轻量)", "S": "模型-S (标准)", "R": "模型-R (严谨)"}

# 8维度评估
DIMENSIONS = [
    ("team_size", "团队规模", ["1-3人", "4-9人", "10人+"]),
    ("duration", "项目周期", ["1-4周", "1-3月", "3月+"]),
    ("risk", "项目风险", ["内部工具", "自研产品", "客户交付/合规"]),
    ("complexity", "技术复杂度", ["简单CRUD", "中等业务逻辑", "分布式/高并发"]),
    ("ai_exp", "团队AI经验", ["新手", "有经验", "成熟"]),
    ("quality", "质量要求", ["可用即可", "行业标准", "合规级"]),
    ("change_freq", "变更频率", ["频繁变更", "中等", "需求稳定"]),
    ("deadline", "交付约束", ["无严格约束", "有deadline", "合同约束"]),
]

# 职责分离规则
SEPARATION_RULES = {
    "forced": [
        ("执行vs验证", "同一任务的执行者和验证者必须是不同AI实例", "确认偏误"),
        ("需求vs需求验证", "编写需求的AI不能验证需求完整性", "需求幻觉"),
        ("安全vs被审计", "安全审查AI不能审查自己的代码", "安全漏洞"),
        ("设计vs开发隔离", "架构设计AI不能独自开发关键模块", "过度设计"),
    ],
    "recommended": [
        ("开发vs测试", "开发AI和测试AI不同实例", "测试独立性"),
        ("编排器vs执行者", "编排器不直接产生代码", "角色清晰"),
        ("阶段间交叉验证", "阶段N的验证者来自阶段N+1", "隔离性"),
    ],
}

# 委托等级
DELEGATION_LEVELS = {
    "AUTO-FULL": {"autonomy": "100%", "human": "不介入", "desc": "样板代码/类型定义"},
    "AUTO-REPORT": {"autonomy": "95%", "human": "完成后确认", "desc": "单元测试/日志"},
    "COLLAB-PROPOSE": {"autonomy": "70%", "human": "方案确认", "desc": "功能开发/Bug修复"},
    "COLLAB-ADVISE": {"autonomy": "50%", "human": "从多方案中选", "desc": "技术选型/架构"},
    "HUMAN-LED": {"autonomy": "10%", "human": "全程主导", "desc": "发布决策/安全审批"},
}

# 门禁矩阵（简化版）
GATES = {
    "requirement": {
        "label": "需求阶段",
        "L": ["P0需求有验收标准", "干系人已确认需求列表"],
        "S": ["需求优先级已排定", "用户画像已建立", "冲突需求已决策"],
        "R": ["需求追溯矩阵已建立", "非功能需求已捕获", "ROI评估已完成"],
    },
    "planning": {
        "label": "规划阶段",
        "L": ["WBS已分解到可执行粒度", "主要风险已识别", "里程碑已定义"],
        "S": ["资源分配合理", "风险登记册已建立", "团队角色已确认"],
        "R": ["成本估算已完成", "沟通计划已制定", "项目终止条件已定义"],
    },
    "architecture": {
        "label": "架构阶段",
        "L": ["技术选型有明确理由", "核心API设计已完成", "数据模型已定义"],
        "S": ["核心ADR已创建", "C4架构图已完成", "非功能需求已定义"],
        "R": ["安全设计评审已完成", "迁移策略已定义"],
    },
    "development": {
        "label": "开发阶段",
        "L": ["代码已提交", "CI流水线绿色", "无P0缺陷"],
        "S": ["Code Review已完成", "测试覆盖>=80%", "AI代码已做专项审查"],
        "R": ["架构审查已通过", "安全审查已通过", "技术债务已记录"],
    },
    "testing": {
        "label": "测试阶段",
        "L": ["所有P0测试通过", "无阻塞缺陷", "核心功能可运行"],
        "S": ["测试通过率>=90%", "性能测试关键API达标", "安全扫描零高危"],
        "R": ["测试通过率>=95%", "全量覆盖率>=90%", "测试退出标准已满足"],
    },
    "release": {
        "label": "发布阶段",
        "L": ["构建成功", "核心功能验证通过"],
        "S": ["回归测试通过", "监控告警已配置", "回滚方案就绪"],
        "R": ["安全扫描通过", "金丝雀验证通过", "发布审批完成"],
    },
    "operations": {
        "label": "运维阶段",
        "L": ["系统可访问", "核心功能正常"],
        "S": ["告警配置正确", "事件响应流程已建立", "用户反馈渠道已开通"],
        "R": ["SLO已定义和监控", "事后复盘流程已建立"],
    },
}

TEMPLATES = {
    "prd": "PRD (产品需求文档)",
    "adr": "ADR (架构决策记录)",
    "wbs": "WBS (工作分解结构)",
    "risk": "风险登记册",
    "sprint": "Sprint计划",
    "test_report": "测试报告",
    "release_note": "发布说明",
    "retro": "Sprint回顾",
}


# ──────────────────────────────────────────────
# 数据结构
# ──────────────────────────────────────────────

@dataclass
class ProjectAssessment:
    name: str = ""
    scores: dict = field(default_factory=lambda: {d[0]: 3 for d in DIMENSIONS})
    project_type: str = "1"
    risk_level: str = "2"
    ai_exp: str = "2"
    tech_stack: str = ""
    constraints: str = ""

    @property
    def model(self) -> str:
        avg = sum(self.scores.values()) / len(self.scores)
        special_type = self.project_type
        if special_type == "4":  # 合规敏感
            return "R"
        if self.scores["team_size"] >= 4 and self.scores["duration"] >= 4:
            return "R"
        if avg >= 3.5:
            return "R"
        if avg >= 2.5:
            return "S"
        return "L"

    @property
    def model_name(self) -> str:
        return MODELS[self.model]

    @property
    def avg_score(self) -> float:
        return sum(self.scores.values()) / len(self.scores)


@dataclass
class AIConfig:
    ai_lead_role: str = ""
    stage_managers: list = field(default_factory=list)
    task_assignments: list = field(default_factory=list)
    max_delegation: str = "COLLAB-PROPOSE"
    has_independent_validator: bool = False


@dataclass
class ProjectCharter:
    assessment: ProjectAssessment = field(default_factory=ProjectAssessment)
    ai_config: AIConfig = field(default_factory=AIConfig)
    team_size: int = 4
    team_composition: str = ""
    timeline: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d"))


# ──────────────────────────────────────────────
# UI 工具函数
# ──────────────────────────────────────────────

def c(text: str, code: str = "") -> str:
    """终端颜色（Windows兼容）"""
    colors = {"green": "32", "yellow": "33", "cyan": "36", "red": "31", "bold": "1"}
    if code and os.name != "nt" or (os.name == "nt" and os.environ.get("WT_SESSION")):
        ccode = colors.get(code, "")
        if ccode:
            return f"\033[{ccode}m{text}\033[0m"
    return text


def prompt(question: str, default: str = "") -> str:
    """带默认值的输入"""
    if default:
        val = input(f"  {question} [{default}]: ").strip()
        return val if val else default
    return input(f"  {question}: ").strip()


def select(options: list, question: str) -> str:
    """选项选择"""
    print(f"\n  {question}")
    for key, label in options:
        print(f"    {key}. {label}")
    while True:
        val = input("  请输入编号: ").strip()
        for key, label in options:
            if val == key:
                return key
        print(c("  [WARN] 无效选择，请重新输入", "yellow"))


def confirm(question: str, default: bool = True) -> bool:
    """确认对话框"""
    hint = "Y/n" if default else "y/N"
    val = input(f"  {question} [{hint}]: ").strip().lower()
    if not val:
        return default
    return val in ("y", "yes")


# ──────────────────────────────────────────────
# Initiator 模块
# ──────────────────────────────────────────────

def run_initiator() -> ProjectCharter:
    """运行项目初始评估完整流程"""
    print(f"\n{'='*60}")
    print(f"  项目启动器 — 8维度评估")
    print(f"{'='*60}")

    p = ProjectAssessment()
    p.name = prompt("项目名称", "MyProject")
    p.project_type = select(PROJECT_TYPES, "项目类型?")
    p.risk_level = select(RISK_LEVELS, "风险等级?")
    p.ai_exp = select(AI_EXPERIENCE, "团队AI使用经验?")
    p.tech_stack = prompt("技术栈 (已知填写，未知直接回车)", "")
    p.constraints = prompt("关键约束 (无直接回车)", "")

    print(f"\n{'─'*60}")
    print(f"  逐维度评分 (1-5):")
    print(f"    1-2=低 | 3=中 | 4-5=高")
    print(f"{'─'*60}")

    for key, label, levels in DIMENSIONS:
        # 先给建议值
        hint_map = {
            "team_size": {"1": "2", "2": "3", "3": "4", "4": "5"},
            "risk": {"1": "1", "2": "3", "3": "5"},
        }
        hint = ""
        if key in hint_map:
            hint = hint_map[key].get(p.project_type, "3")

        while True:
            default_str = hint or "3"
            val = prompt(f"  {label} ({levels[0]}/{levels[1]}/{levels[2]})", default_str)
            try:
                score = int(val)
                if 1 <= score <= 5:
                    p.scores[key] = score
                    break
                print("    请输入1-5之间的数字")
            except ValueError:
                print("    请输入数字")

    # 结果
    print(f"\n{'='*60}")
    print(f"  评估结果")
    print(f"{'='*60}")
    print(f"  项目: {p.name}")
    print(f"  模型: {c(p.model_name, 'bold')}")
    for key, label, _ in DIMENSIONS:
        bar = "█" * p.scores[key] + "░" * (5 - p.scores[key])
        print(f"    {label:12s} {p.scores[key]}/5 {bar}")
    print(f"  {'─'*40}")
    print(f"    加权总分: {p.avg_score:.2f}/5")
    print(f"    推荐模型: {c(p.model_name, 'green')}")

    # AI配置
    print(f"\n{'─'*60}")
    print(f"  AI角色配置")
    print(f"{'─'*60}")
    ai = AIConfig()
    if p.model == "L":
        print(f"  [建议] AI主管: 开发者兼任 | 委托上限: AUTO-FULL")
        ai.ai_lead_role = "开发者兼任"
        ai.max_delegation = "AUTO-FULL"
        ai.has_independent_validator = False
    elif p.model == "S":
        print(f"  [建议] AI主管: 架构师兼任 | 委托上限: COLLAB-PROPOSE")
        ai.ai_lead_role = "架构师兼任"
        ai.max_delegation = "COLLAB-PROPOSE"
        ai.has_independent_validator = confirm("  配置独立验证者?", False)
    else:
        print(f"  [建议] AI主管: 专职AI架构师 | 委托上限: COLLAB-ADVISE")
        ai.ai_lead_role = "专职AI架构师"
        ai.max_delegation = "COLLAB-ADVISE"
        ai.has_independent_validator = confirm("  配置独立验证者?", True)

    # 团队配置
    team = prompt("团队人数", "4")
    comp = prompt("团队构成 (如: 1后端+1前端+1测试+1PM)", "1PM/后端+1前端+1测试+AI辅助")

    # 时间线
    tl = prompt("预计周期", "6-8周 (2个Sprint)")

    charter = ProjectCharter(
        assessment=p,
        ai_config=ai,
        team_size=int(team) if team.isdigit() else 4,
        team_composition=comp,
        timeline=tl,
    )
    return charter


# ──────────────────────────────────────────────
# 项目章程生成
# ──────────────────────────────────────────────

def generate_charter(charter: ProjectCharter, output_path: str = "./project-charter.md"):
    """生成项目章程Markdown文件"""
    p = charter.assessment
    ai = charter.ai_config

    lines = [
        f"# 项目章程: {p.name}",
        "",
        f"生成工具: SDDLC CLI v1.0",
        f"生成日期: {charter.created_at}",
        "",
        "---",
        "",
        "## 项目概要",
        "",
        "| 字段 | 值 |",
        "|------|-----|",
        f"| 项目名称 | {p.name} |",
        f"| 实施模型 | **{p.model}** |",
        f"| 预计周期 | {charter.timeline} |",
        f"| 团队配置 | {charter.team_size}人 ({charter.team_composition}) |",
        f"| 技术栈 | {p.tech_stack or '待定'} |",
        f"| 风险等级 | {dict(RISK_LEVELS).get(p.risk_level, '中')} |",
        f"| AI经验 | {dict(AI_EXPERIENCE).get(p.ai_exp, '有经验')} |",
        "",
        "---",
        "## 8维度评估",
        "",
        "| 维度 | 评分 |",
        "|------|:----:|",
    ]
    for key, label, _ in DIMENSIONS:
        lines.append(f"| {label} | {p.scores[key]}/5 |")

    lines += [
        "",
        f"**加权总分: {p.avg_score:.2f}/5 → 模型 {p.model}**",
        "",
        "---",
        "## AI配置",
        "",
        "| 属性 | 值 |",
        "|------|-----|",
        f"| AI主管 | {ai.ai_lead_role} |",
        f"| 委托等级上限 | {ai.max_delegation} |",
        f"| 独立验证者 | {'配置' if ai.has_independent_validator else '不配置'} |",
        "",
        "### 职责分离规则",
        "",
        "强制规则（不可违反）:",
    ]
    for name, desc, risk in SEPARATION_RULES["forced"]:
        lines.append(f"- [ ] {name}: {desc} — 违反风险: {risk}")

    lines += ["", "推荐规则（尽量遵守）:"]
    for name, desc, reason in SEPARATION_RULES["recommended"]:
        lines.append(f"- [ ] {name}: {desc} — 原因: {reason}")

    lines += [
        "",
        "---",
        "## 阶段门禁标准",
        "",
        "| 阶段 | 通过条件 |",
        "|------|---------|",
    ]
    for gkey, gate in GATES.items():
        items = gate["L"] + gate.get("S", [])
        summary = "; ".join(items[:3])
        if len(items) > 3:
            summary += f"... (+{len(items)-3})"
        lines.append(f"| {gate['label']} | {summary} |")

    lines += [
        "",
        "---",
        f"*生成于 {charter.created_at} | SDDLC CLI*",
        "",
    ]

    content = "\n".join(lines)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)
    return content


# ──────────────────────────────────────────────
# AI Crew 模块
# ──────────────────────────────────────────────

def run_ai_crew():
    """AI角色配置交互"""
    print(f"\n{'='*60}")
    print(f"  AI角色配置与责任链")
    print(f"{'='*60}")

    model = select(
        [("L", "模型-L (轻量)"), ("S", "模型-S (标准)"), ("R", "模型-R (严谨)")],
        "项目模型?",
    )

    print(f"\n  ── 第1层: AI主管 ──")
    lead_hints = {"L": "开发者兼任", "S": "架构师兼任", "R": "专职AI架构师"}
    lead = prompt("  AI主管角色", lead_hints[model])
    inst = prompt("  实例ID", f"ai-lead-{model.lower()}-v1")

    print(f"\n  ── 第2层: 阶段AI经理 ──")
    stages = ["需求", "架构", "开发", "测试", "发布", "运维"]
    if model == "L":
        stages = []
        print("  (模型-L: 不设阶段AI经理)")
    elif model == "S":
        stages = ["架构", "开发", "测试"]
        print("  (模型-S: 架构/开发/测试阶段设置)")

    managers = []
    for s in stages:
        if confirm(f"  为【{s}】阶段设置AI经理?", s in ("架构", "开发")):
            role = prompt(f"    {s}阶段AI经理角色", f"{s}AI经理")
            vid = prompt(f"    实例ID", f"{s}-mgr-v1")
            managers.append({"phase": s, "role": role, "id": vid})

    print(f"\n  ── 第3层: 任务AI执行者 ──")
    tasks = []
    while confirm("  添加一个任务?"):
        task_name = prompt("    任务名称", "任务1")
        executor = prompt("    执行AI", "dev-ai-v1")
        validator = prompt("    验证AI (不能与执行者相同)", "tst-ai-v1")
        dl = select(
            [("AUTO-FULL", "AUTO-FULL (100%自主)"),
             ("AUTO-REPORT", "AUTO-REPORT (95%自主)"),
             ("COLLAB-PROPOSE", "COLLAB-PROPOSE (70%自主)"),
             ("COLLAB-ADVISE", "COLLAB-ADVISE (50%自主)"),
             ("HUMAN-LED", "HUMAN-LED (10%自主)")],
            f"    委托等级",
        )
        tasks.append({"task": task_name, "executor": executor, "validator": validator, "level": dl})
        if not confirm("  继续添加?", False):
            break

    # 输出
    print(f"\n{'='*60}")
    print(f"  AI配置清单")
    print(f"{'='*60}")
    print(f"\n  AI主管: {lead} ({inst})")
    print(f"  委托上限: {DELEGATION_LEVELS.get(lead, {}).get('autonomy', 'N/A')}")
    if managers:
        print(f"\n  阶段AI经理:")
        for m in managers:
            print(f"    [{m['phase']}] {m['role']} ({m['id']})")
    print(f"\n  任务分配:")
    for t in tasks:
        print(f"    [{t['level']}] {t['task']}")
        print(f"      执行: {t['executor']}  验证: {t['validator']}")
        # 检查职责分离
        if t["executor"] == t["validator"]:
            print(f"      {c('[WARN] 执行者和验证者相同! 违反职责分离规则', 'red')}")

    return {"lead": lead, "instance": inst, "managers": managers, "tasks": tasks}


# ──────────────────────────────────────────────
# Quality Gate 模块
# ──────────────────────────────────────────────

def run_gate(phase: str = ""):
    """门禁检查"""
    if not phase:
        print(f"\n{'='*60}")
        print(f"  阶段门禁检查")
        print(f"{'='*60}")
        options = [(k, f"{v['label']}") for k, v in GATES.items()]
        phase = select(options, "选择检查阶段?")

    gate = GATES.get(phase)
    if not gate:
        print(c(f"  未知阶段: {phase}", "red"))
        return

    model = select([("L", "L"), ("S", "S"), ("R", "R")], "项目模型?")

    print(f"\n  {'='*60}")
    print(f"  门禁: {gate['label']} (模型-{model})")
    print(f"  {'='*60}")

    all_items = []
    if model == "L":
        all_items = gate["L"]
    elif model == "S":
        all_items = gate["L"] + gate.get("S", [])
    else:
        all_items = gate["L"] + gate.get("S", []) + gate.get("R", [])

    results = {"passed": 0, "failed": 0, "conditional": 0, "items": []}
    for item in all_items:
        print(f"\n    □ {item}")
        ans = select(
            [("1", "[PASS] 通过"),
             ("2", "[COND] 有条件通过"),
             ("3", "[FAIL] 不通过")],
            "  结果?",
        )
        if ans == "1":
            results["passed"] += 1
            results["items"].append({"item": item, "result": "PASS"})
        elif ans == "2":
            results["conditional"] += 1
            results["items"].append({"item": item, "result": "CONDITIONAL"})
        else:
            results["failed"] += 1
            results["items"].append({"item": item, "result": "FAIL"})

    print(f"\n  {'─'*40}")
    print(f"  结果: PASS={results['passed']} COND={results['conditional']} FAIL={results['failed']}")
    if results["failed"] == 0:
        print(f"  {c('结论: 通过 ✓', 'green')}")
    elif results["conditional"] > 0 and results["failed"] == 0:
        print(f"  {c('结论: 有条件通过 (需在期限内修复)', 'yellow')}")
    else:
        print(f"  {c('结论: 不通过 — 修复后方可进入下一阶段', 'red')}")

    return results


# ──────────────────────────────────────────────
# Templates 模块
# ──────────────────────────────────────────────

def show_template(name: str):
    """输出指定模板"""
    templates_content = {
        "prd": """# 产品需求文档 (PRD)

## 1. 基本信息
- 项目名称: [名称]
- 版本: v[版本号]
- 作者: [作者]
- 日期: [日期]

## 2. 问题陈述
[描述要解决的问题]

## 3. 目标与度量
- 目标1: [描述] → 成功标准: [指标]
- 目标2: [描述] → 成功标准: [指标]

## 4. 功能需求

### P0 (Must Have)
| ID | 需求描述 | 验收标准 | 优先级 |
|----|---------|---------|-------|
| REQ-001 | [描述] | [标准] | P0 |

### P1 (Should Have)
...

### P2 (Could Have)
...

## 5. 不做清单
- [明确本次不做的需求]

## 6. 风险与缓解
| 风险 | 概率 | 影响 | 缓解措施 |
|------|------|------|---------|
""",
        "adr": """# ADR-[序号]: [决策标题]

## 状态
[提案中 / 已接受 / 已废弃 / 被取代]

## 上下文
[背景和决策原因]

## 决策
[选择了什么方案]

## 理由
- [核心理由1]
- [核心理由2]

## 后果
- 正面: [正面影响]
- 负面: [负面影响]

## 替代方案
- 方案A: [不选原因]
- 方案B: [不选原因]
""",
        "wbs": """# 工作分解结构 (WBS)

## 1. 阶段: [阶段名]
### 1.1 模块: [模块名]
- [任务1] (估算: Nd)
- [任务2] (估算: Nd)
### 1.2 模块: [模块名]
- [任务1] (估算: Nd)

---
估算总计: [N] 人天
""",
        "risk": """# 风险登记册

| 编号 | 风险描述 | 概率 | 影响 | 等级 | 应对策略 | 应对措施 | 负责人 |
|------|---------|:----:|:----:|:----:|---------|---------|-------|
| RISK-001 | [描述] | 高/中/低 | 高/中/低 | L/M/H | 规避/减轻/转移/接受 | [措施] | [角色] |
""",
        "sprint": """# Sprint [N] 计划

## Sprint信息
- 周期: [开始] → [结束] ([N]天)
- 目标: [一句话描述]

## Backlog
| 任务 | 负责人 | 估算(SP) | 状态 |
|------|--------|---------|------|
| [任务] | [人] | [N] | To Do / In Progress / Done |

## 里程碑
- Day 1: [目标]
- Day [N/2]: [目标]
- Day N: Sprint Review
""",
        "test_report": """# 测试报告

## 概要
- 测试范围: [范围]
- 执行用例: [N] 条
- 通过率: [N]%
- 覆盖率: [N]%

## 缺陷统计
| 级别 | 数量 | 已修复 | 遗留 |
|------|:----:|:------:|:----:|
| P0 | [N] | [N] | [N] |
| P1 | [N] | [N] | [N] |
| P2 | [N] | [N] | [N] |

## 结论
[推荐发布/条件发布/延迟发布]
""",
        "release_note": """# 发布说明 v[N].[N].[N]

## 新增
- [功能1]
- [功能2]

## 修复
- [Bug1]
- [Bug2]

## 变更
- [变更说明]

## 已知问题
- [问题1]
""",
        "retro": """# Sprint [N] 回顾

## 参与人
[列表]

## 做得好的 (What Went Well)
- [点1]
- [点2]

## 可以改进的 (What Could Be Improved)
- [点1]
- [点2]

## 改进项 (TOP 3)
| # | 改进项 | 负责人 | 截止 | 状态 |
|---|--------|-------|------|------|
| 1 | [改进] | [人] | [日] | 待执行 |
""",
    }

    if name in templates_content:
        print(f"\n{'='*60}")
        print(f"  模板: {name.upper()}")
        print(f"{'='*60}\n")
        print(templates_content[name])
    else:
        print(c(f"  未知模板: {name}", "red"))
        print(f"  可用模板: {', '.join(TEMPLATES.keys())}")


def list_templates():
    """列出所有可用模板"""
    print(f"\n{'='*60}")
    print(f"  SDDLC 模板库")
    print(f"{'='*60}")
    for key, label in TEMPLATES.items():
        print(f"  {key:20s} {label}")
    print(f"\n  使用: python sddlc-cli.py templates show <name>")


# ──────────────────────────────────────────────
# 主菜单
# ──────────────────────────────────────────────

def main():
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        if cmd == "init":
            charter = run_initiator()
            if "--json" in sys.argv:
                print(json.dumps(asdict(charter), ensure_ascii=False, indent=2))
            else:
                path = os.path.join(os.getcwd(), f"{charter.assessment.name or 'project'}-charter.md")
                generate_charter(charter, path)
                print(f"\n  {c(f'项目章程已保存: {path}', 'green')}")
        elif cmd == "ai-crew":
            run_ai_crew()
        elif cmd == "gate":
            phase = sys.argv[2] if len(sys.argv) > 2 else ""
            run_gate(phase)
        elif cmd == "templates":
            sub = sys.argv[2] if len(sys.argv) > 2 else "list"
            if sub == "list":
                list_templates()
            elif sub == "show" and len(sys.argv) > 3:
                show_template(sys.argv[3])
            else:
                print("用法: python sddlc-cli.py templates list|show <name>")
        else:
            print(f"未知命令: {cmd}")
            print("可用命令: init, ai-crew, gate, templates")
        return

    # 交互式主菜单
    while True:
        print(f"\n{'='*60}")
        print(f"  SDDLC CLI v1.0 — 软件开发全流程工具")
        print(f"  零依赖 | Python标准库 | 离线可用")
        print(f"{'='*60}")
        print(f"  1. 🚀 项目启动 (Initiator)")
        print(f"     → 8维度评估 → 选模型 → 配AI → 出章程")
        print(f"  2. 🤖 AI角色配置 (AI Crew)")
        print(f"     → 4层AI角色 → 职责分离 → 委托等级")
        print(f"  3. 🛡️ 阶段门禁检查 (Quality Gate)")
        print(f"     → 8阶段×3模型 门禁检查")
        print(f"  4. 📋 模板库 (Templates)")
        print(f"     → PRD/ADR/WBS/测试报告等模板")
        print(f"  0. 退出")

        choice = input(f"\n  请选择 [0-4]: ").strip()
        if choice == "1":
            charter = run_initiator()
            path = os.path.join(os.getcwd(), "project-charter.md")
            generate_charter(charter, path)
            print(f"\n  {c(f'项目章程已保存: {path}', 'green')}")
        elif choice == "2":
            run_ai_crew()
        elif choice == "3":
            run_gate()
        elif choice == "4":
            list_templates()
            name = input("  输入模板名查看内容 (回车返回菜单): ").strip()
            if name:
                show_template(name)
                input("  按回车返回菜单...")
        elif choice in ("0", "q", "quit"):
            print(f"\n  {c('再见!', 'green')}")
            sys.exit(0)


if __name__ == "__main__":
    main()
