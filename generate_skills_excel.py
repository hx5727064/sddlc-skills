#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 SDDLC 技能体系 Excel 表格"""

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "SDDLC Skills"

# ── 样式 ──
header_font = Font(name="Microsoft YaHei", bold=True, color="FFFFFF", size=11)
header_fill = PatternFill(start_color="1A1A2E", end_color="1A1A2E", fill_type="solid")
sub_fill = PatternFill(start_color="F0F0F5", end_color="F0F0F5", fill_type="solid")
body_font = Font(name="Microsoft YaHei", size=10)
thin_border = Border(
    left=Side(style="thin", color="CCCCCC"),
    right=Side(style="thin", color="CCCCCC"),
    top=Side(style="thin", color="CCCCCC"),
    bottom=Side(style="thin", color="CCCCCC"),
)
wrap_align = Alignment(wrap_text=True, vertical="top")

# Layer fills
l1_fill = PatternFill(start_color="FFF0F0", end_color="FFF0F0", fill_type="solid")  # red tint
l2_fill = PatternFill(start_color="F0F5FF", end_color="F0F5FF", fill_type="solid")  # blue tint
l3_fill = PatternFill(start_color="F0FFF5", end_color="F0FFF5", fill_type="solid")  # green tint

# ── 列宽 ──
widths = [5, 22, 14, 10, 12, 45, 30, 18, 22]
for i, w in enumerate(widths, 1):
    ws.column_dimensions[get_column_letter(i)].width = w

# ── 表头 ──
headers = ["#", "技能名", "中文名", "层级", "类型", "说明", "调用方式", "依赖", "调用链"]
for col, h in enumerate(headers, 1):
    cell = ws.cell(row=1, column=col, value=h)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal="center", vertical="center")
    cell.border = thin_border

# ── 数据 ──
skills = [
    # (序号, 技能名, 中文名, 层级, 类型, 说明, 调用方式, 依赖, 调用链, layer)
    (1, "sddlc-initiator", "项目启动器", "第1层", "编排型",
     "项目8维度评估→选L/S/R模型→配AI角色→生成项目章程→启动开发流程。是整个SDDLC的入口。",
     '触发词: 项目启动/项目评估/流程裁剪\nskill("sddlc-initiator")',
     "无（需用户提供项目基本信息）",
     "→ sddlc-ai-crew\n→ sddlc-quality-gate\n→ 阶段技能链",
     1),

    # Layer separator
    (None, None, None, None, None, None, None, None, None, 0),

    (2, "sddlc-requirement", "需求阶段", "第2层", "阶段执行型",
     "需求来源识别、用户访谈/问卷/工作坊、RICE优先级排序、验收标准三段式定义、产出PRD。",
     '触发词: 需求阶段/PRD/需求收集\nskill("sddlc-requirement")',
     "项目章程（来自 initiator）",
     "→ sddlc-quality-gate\n→ sddlc-templates\n→ 交接→sddlc-planning",
     2),

    (3, "sddlc-planning", "项目规划", "第2层", "阶段执行型",
     "WBS工作分解(2-4层)、风险评估登记册、Sprint排期/看板、成本估算、项目计划。",
     '触发词: 规划阶段/WBS/Sprint计划\nskill("sddlc-planning")',
     "PRD（来自 requirement）",
     "→ sddlc-quality-gate\n→ sddlc-templates\n→ 交接→sddlc-architecture",
     2),

    (4, "sddlc-architecture", "架构设计", "第2层", "阶段执行型",
     "技术选型决策矩阵、ADR架构决策记录、C4模型架构图、API/数据库设计、NFR非功能需求规格。",
     '触发词: 架构阶段/技术选型/ADR\nskill("sddlc-architecture")',
     "项目计划（来自 planning）",
     "→ sddlc-quality-gate\n→ sddlc-templates\n→ 交接→sddlc-development",
     2),

    (5, "sddlc-development", "迭代开发", "第2层", "阶段执行型",
     "Sprint管理、Git分支策略、CI流水线、AI协作开发5步法(委托等级)、Code Review、AI代码审查。",
     '触发词: 开发阶段/Sprint/AI协作\nskill("sddlc-development")',
     "架构设计（来自 architecture）",
     "→ sddlc-quality-gate\n→ sddlc-ai-crew\n→ 交接→sddlc-testing",
     2),

    (6, "sddlc-testing", "质量保障", "第2层", "阶段执行型",
     "测试金字塔策略、等价类/边界值用例设计、AI代码专项测试(覆盖≥90%)、自动化框架选型。",
     '触发词: 测试阶段/QA/测试策略\nskill("sddlc-testing")',
     "源码+CI（来自 development）",
     "→ sddlc-quality-gate\n→ sddlc-templates\n→ 交接→sddlc-release",
     2),

    (7, "sddlc-release", "部署发布", "第2层", "阶段执行型",
     "发布策略(蓝绿/金丝雀/滚动)、发布检查清单、一键回滚方案、发布说明、监控告警就绪检查。",
     '触发词: 发布阶段/CI/CD/上线\nskill("sddlc-release")',
     "测试报告（来自 testing）",
     "→ sddlc-quality-gate\n→ 交接→sddlc-operations",
     2),

    (8, "sddlc-operations", "运维反馈", "第2层", "阶段执行型",
     "监控配置(黄金信号)、SLO/SLI/错误预算定义、事件响应(P0-P3分级)、用户反馈闭环。",
     '触发词: 运维阶段/SLO/监控\nskill("sddlc-operations")',
     "发布报告（来自 release）",
     "→ sddlc-quality-gate\n→ 交接→sddlc-retrospective",
     2),

    (9, "sddlc-retrospective", "复盘改进", "第2层", "阶段执行型",
     "Sprint回顾/阶段复盘/项目整体复盘/事件复盘4种类型、5Whys根因分析、改进计划与跟踪。",
     '触发词: 复盘/Retrospective/改进\nskill("sddlc-retrospective")',
     "运维数据（来自 operations）",
     "闭环→改进项→下个项目/迭代",
     2),

    (None, None, None, None, None, None, None, None, None, 0),

    (10, "sddlc-ai-crew", "AI角色配置", "第3层", "支撑型",
     "配置4层AI角色(AI主管→阶段经理→执行者→实例身份)、生成职责分离矩阵(强制/推荐规则)、AI委托等级定义。",
     '触发词: AI配置/责任链/AI角色\nskill("sddlc-ai-crew")',
     "项目模型（来自 initiator）",
     "被 initiator 调用，也可独立使用",
     3),

    (11, "sddlc-quality-gate", "阶段门禁", "第3层", "支撑型",
     "8阶段×3模型门禁矩阵(108项检查)、有条件通过/拒绝规则、门禁结果记录、例外处理。",
     '触发词: 门禁检查/质量门禁\nskill("sddlc-quality-gate")',
     "阶段产出物",
     "被 initiator + 所有阶段技能调用",
     3),

    (12, "sddlc-templates", "模板库", "第3层", "支撑型",
     "全套SDLC模板：PRD/用户画像/验收标准/ADR/C4模型/API设计/WBS/风险登记册/Sprint计划/测试报告/发布说明等。",
     '触发词: 模板/文档模板/PRD模板\nskill("sddlc-templates")',
     "无",
     "任意阶段按需调用",
     3),
]

# ── 写入 ──
row = 2
for sk in skills:
    if sk[0] is None:
        # separator row
        sep_cell = ws.cell(row=row, column=1, value="")
        for c in range(1, 10):
            cell = ws.cell(row=row, column=c)
            cell.border = Border(bottom=Side(style="medium", color="999999"))
        if sk[9] == 0:
            ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=9)
            sep_cell = ws.cell(row=row, column=1)
            sep_cell.value = "—— 第2层：8个阶段执行技能（按SDLC顺序执行） ——"
            sep_cell.font = Font(size=10, italic=True, color="888888")
            sep_cell.alignment = Alignment(horizontal="center")
        row += 1
        continue

    idx, name, cn, layer, stype, desc, invoke, dep, chain, lay = sk

    layer_fill = {1: l1_fill, 2: l2_fill, 3: l3_fill}.get(lay, None)

    values = [idx, name, cn, layer, stype, desc, invoke, dep, chain]
    for col, val in enumerate(values, 1):
        cell = ws.cell(row=row, column=col, value=val)
        cell.font = body_font
        cell.alignment = wrap_align
        cell.border = thin_border
        if layer_fill:
            cell.fill = layer_fill

    row += 1

# ── 冻结首行 ──
ws.freeze_panes = "A2"

# ── 自动筛选 ──
ws.auto_filter.ref = f"A1:I{row-1}"

# ── 保存 ──
path = r"C:\Users\黄旭\Documents\软件开发项目流程梳理\sddlc-skills-catalog.xlsx"
wb.save(path)
print(f"Excel saved: {path}")
print(f"Total rows: {row-2} data rows")
