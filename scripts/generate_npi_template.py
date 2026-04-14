#!/usr/bin/env python3
"""
Generate Lenovo NPI Master Schedule Excel Template
Based on the NPI knowledge base: PDx process, 78-week L/T, standard milestones.
"""

import openpyxl
from openpyxl.styles import (
    Font, PatternFill, Alignment, Border, Side
)
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from datetime import date, timedelta

wb = openpyxl.Workbook()

# ── Color Palette (Lenovo brand-aligned) ──
HEADER_FILL = PatternFill(start_color="E2231A", end_color="E2231A", fill_type="solid")  # Lenovo Red
HEADER_FONT = Font(name="Microsoft YaHei", size=11, bold=True, color="FFFFFF")
SUB_HEADER_FILL = PatternFill(start_color="333333", end_color="333333", fill_type="solid")
SUB_HEADER_FONT = Font(name="Microsoft YaHei", size=10, bold=True, color="FFFFFF")

PHASE_FILLS = {
    "PD0": PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid"),
    "PD1": PatternFill(start_color="D9EAD3", end_color="D9EAD3", fill_type="solid"),
    "PD2": PatternFill(start_color="D0E0F0", end_color="D0E0F0", fill_type="solid"),
    "PD3": PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid"),
    "PD4": PatternFill(start_color="EAD1DC", end_color="EAD1DC", fill_type="solid"),
    "PD5": PatternFill(start_color="CFE2F3", end_color="CFE2F3", fill_type="solid"),
    "PD6": PatternFill(start_color="B6D7A8", end_color="B6D7A8", fill_type="solid"),
}
GATE_FILL = PatternFill(start_color="FFD966", end_color="FFD966", fill_type="solid")
GATE_FONT = Font(name="Microsoft YaHei", size=10, bold=True, color="333333")
NORMAL_FONT = Font(name="Microsoft YaHei", size=10)
THIN_BORDER = Border(
    left=Side(style="thin"), right=Side(style="thin"),
    top=Side(style="thin"), bottom=Side(style="thin"),
)
CENTER_ALIGN = Alignment(horizontal="center", vertical="center", wrap_text=True)
LEFT_ALIGN = Alignment(horizontal="left", vertical="center", wrap_text=True)


def style_range(ws, row, col_start, col_end, font=None, fill=None, alignment=None, border=None):
    for c in range(col_start, col_end + 1):
        cell = ws.cell(row=row, column=c)
        if font: cell.font = font
        if fill: cell.fill = fill
        if alignment: cell.alignment = alignment
        if border: cell.border = border


def apply_cell_style(cell, font=None, fill=None, alignment=None, border=None):
    if font: cell.font = font
    if fill: cell.fill = fill
    if alignment: cell.alignment = alignment
    if border: cell.border = border


# ═══════════════════════════════════════════════════════════════
# Sheet 1: NPI Master Schedule (NPI主排程)
# ═══════════════════════════════════════════════════════════════
ws1 = wb.active
ws1.title = "NPI Master Schedule"
ws1.sheet_properties.tabColor = "E2231A"

# Column widths
col_widths = {
    "A": 6, "B": 18, "C": 36, "D": 10, "E": 12, "F": 12,
    "G": 14, "H": 14, "I": 16, "J": 14, "K": 14,
    "L": 16, "M": 18, "N": 30,
}
for col, w in col_widths.items():
    ws1.column_dimensions[col].width = w

# Title rows
ws1.merge_cells("A1:N1")
title_cell = ws1["A1"]
title_cell.value = "Lenovo NPI Master Schedule — 联想NPI主排程表"
apply_cell_style(title_cell, Font(name="Microsoft YaHei", size=16, bold=True, color="E2231A"),
                 None, Alignment(horizontal="center", vertical="center"))

ws1.merge_cells("A2:N2")
info_cell = ws1["A2"]
info_cell.value = "Project: [Project Name]  |  Product Line: [ThinkPad / ThinkBook / LOQ]  |  Factory: [LB / Compal / Quanta]  |  Start Date: [YYYY-MM-DD]"
apply_cell_style(info_cell, Font(name="Microsoft YaHei", size=10, italic=True, color="666666"),
                 None, Alignment(horizontal="center", vertical="center"))

# Header row
headers = [
    "No.", "Phase\n阶段", "Task\n任务名称", "Duration\n天数",
    "Start\n开始日期", "End\n结束日期", "Owner\n负责人",
    "Status\n状态", "Completion %\n完成度", "Risk Level\n风险等级",
    "Dependencies\n前置任务", "Gate Review\n评审门",
    "Remarks\n备注", "Issue / Blocker\n问题/阻塞"
]
for col_idx, h in enumerate(headers, 1):
    cell = ws1.cell(row=3, column=col_idx, value=h)
    apply_cell_style(cell, HEADER_FONT, HEADER_FILL, CENTER_ALIGN, THIN_BORDER)
ws1.row_dimensions[3].height = 40

# Task data based on knowledge base
BASE_DATE = date(2026, 4, 6)  # A Monday

tasks = [
    # (No, Phase, Task, Duration, Owner, Gate, Risk, Remarks, Dependencies)
    ("1.0", "PD0", "项目立项", "", "", "Gate 0", "", "", ""),
    ("1.1", "", "  市场调研与产品定义", 10, "产品经理", "", "", "MRD/PRD", ""),
    ("1.2", "", "  可行性分析", 5, "产品经理", "", "", "", "1.1"),
    ("1.3", "", "  立项审批 (Go/No-Go)", 3, "TPM经理", "Gate 0", "", "Go/No-Go决策", "1.2"),
    ("1.4", "", "  团队组建与角色分工", 3, "TPM经理", "", "", "ID/EE/ME/Thermal/SW", "1.3"),

    ("2.0", "PD1", "产品定义", "", "", "Gate 1", "", "", ""),
    ("2.1", "", "  PRD/MRD评审", 5, "产品经理", "", "", "", "1.4"),
    ("2.2", "", "  ID设计启动", 21, "ID设计师", "", "", "", "2.1"),
    ("2.3", "", "  EE架构设计", 14, "EE工程师", "", "", "", "2.1"),
    ("2.4", "", "  ME架构设计", 14, "ME工程师", "", "", "", "2.1"),
    ("2.5", "", "  PDx流程SS O/L制定", 7, "TPM经理", "", "", "Master Schedule", "2.1"),
    ("2.6", "", "  风险管理计划制定", 5, "TPM经理", "", "", "", "2.1"),
    ("2.7", "", "  Gate 1: 设计方案锁定", 3, "TPM经理", "Gate 1", "", "", "2.2,2.3,2.4,2.5"),

    ("3.0", "PD2", "详细设计", "", "", "Gate 2", "", "", ""),
    ("3.1", "", "  原理图设计", 21, "EE工程师", "", "", "", "2.7"),
    ("3.2", "", "  PCB Layout", 14, "EE工程师", "", "", "", "3.1"),
    ("3.3", "", "  结构详细设计", 21, "ME工程师", "", "", "", "2.7"),
    ("3.4", "", "  模具开发启动 (T0/T1)", 84, "模具工程师", "", "High", "16-20周模具周期", "3.3"),
    ("3.5", "", "  DFM/DFA评审", 5, "ME工程师", "", "", "", "3.3"),
    ("3.6", "", "  热设计评审", 5, "Thermal工程师", "", "", "", "3.1"),
    ("3.7", "", "  EMC设计评审", 3, "EE工程师", "", "", "", "3.2"),
    ("3.8", "", "  治具设计方案", 7, "治具工程师", "", "", "", "3.5"),
    ("3.9", "", "  测试方案制定", 5, "测试工程师", "", "", "", "3.5,3.6,3.7"),
    ("3.10", "", "  SOP工艺文件编写", 10, "工艺工程师", "", "", "", "3.5"),
    ("3.11", "", "  BOM确认与物料长周期下单", 5, "物料计划", "", "High", "面板18周L/T", "2.7"),
    ("3.12", "", "  Gate 2: 设计完成评审", 3, "TPM经理", "Gate 2", "", "", "3.1,3.3,3.9,3.11"),

    ("4.0", "PD3", "EVT工程验证", "", "", "Gate 3", "", "", ""),
    ("4.1", "", "  治具制作与验证", 14, "治具工程师", "", "", "14-21天", "3.8"),
    ("4.2", "", "  样品面板下单与跟进", 126, "TPM", "", "High", "18周面板L/T", "3.11"),
    ("4.3", "", "  产线布局与工位规划", 5, "IE工程师", "", "", "", "3.10,3.8"),
    ("4.4", "", "  测试设备校准与准备", 5, "测试工程师", "", "", "", "3.9"),
    ("4.5", "", "  物料齐套确认", 3, "物料计划", "", "", "", "4.2,3.11"),
    ("4.6", "", "  EVT试产执行", 5, "TPM团队", "", "", "", "4.1,4.5,4.3,4.4"),
    ("4.7", "", "  EVT试产问题收集与分类", 3, "TPM团队", "", "", "", "4.6"),
    ("4.8", "", "  EVT问题整改", 7, "TPM团队", "", "", "", "4.7"),
    ("4.9", "", "  Gate 3: EVT通过评审", 3, "TPM经理", "Gate 3", "", "", "4.8"),

    ("5.0", "PD4", "DVT设计验证", "", "", "Gate 4", "", "", ""),
    ("5.1", "", "  DVT验证测试", 7, "测试工程师", "", "", "", "4.9"),
    ("5.2", "", "  可靠性测试（温湿度/振动/跌落）", 14, "可靠性实验室", "", "", "14天测试周期", "4.9"),
    ("5.3", "", "  SIT系统测试", 21, "SIT团队", "", "High", "功能/性能/兼容/EMC", "5.1"),
    ("5.4", "", "  DVT问题分析与整改", 7, "TPM团队", "", "", "", "5.1,5.2"),
    ("5.5", "", "  ECO流程执行", 7, "TPM", "", "", "", "5.4"),
    ("5.6", "", "  机械变更确认（如有）", 5, "ME工程师", "", "", "含模具T2/T3修模", "5.4"),
    ("5.7", "", "  Gate 4: DVT通过评审", 3, "TPM经理", "Gate 4", "", "", "5.3,5.5,5.6"),

    ("6.0", "PD5", "PVT生产验证", "", "", "Gate 5", "", "", ""),
    ("6.1", "", "  PVT小批量试产", 5, "TPM团队", "", "", "", "5.7"),
    ("6.2", "", "  PVT产线能力验证", 5, "IE工程师", "", "", "", "6.1"),
    ("6.3", "", "  PVT良率爬坡", 7, "质量工程师", "", "", "目标>95%", "6.1"),
    ("6.4", "", "  PVT问题整改", 5, "TPM团队", "", "", "", "6.2,6.3"),
    ("6.5", "", "  模具最终修模（T4/T5）", 7, "模具工程师", "", "", "", "5.7"),
    ("6.6", "", "  Gate 5: PVT通过评审", 3, "TPM经理", "Gate 5", "", "", "6.4,6.5"),

    ("7.0", "PD6", "量产", "", "", "Gate 6", "", "", ""),
    ("7.1", "", "  产能爬坡计划制定", 3, "TPM经理", "", "", "", "6.6"),
    ("7.2", "", "  产能爬坡执行", 14, "生产团队", "", "", "", "7.1"),
    ("7.3", "", "  量产质量指标验证", 7, "质量工程师", "", "", "", "7.2"),
    ("7.4", "", "  BOM最终版本发布", 3, "物料计划", "", "", "", "6.6"),
    ("7.5", "", "  量产SOP终版确认", 3, "工艺工程师", "", "", "", "7.2"),
    ("7.6", "", "  量产移交评审", 3, "TPM经理", "Gate 6", "", "项目交接", "7.3,7.4,7.5"),
    ("7.7", "", "  稳定量产与首批出货", 84, "生产团队", "", "", "", "7.6"),
]

# Calculate dates
current_date = BASE_DATE
gate_rows = []
for row_idx, task in enumerate(tasks):
    r = row_idx + 4  # Excel row
    no, phase, name, duration, owner, gate, risk, remarks, deps = task

    is_gate_header = phase and name and not name.startswith("  ")
    is_sub_task = name and name.startswith("  ")

    # Calculate dates for sub-tasks
    if is_sub_task and isinstance(duration, int):
        start = current_date
        end = start + timedelta(days=duration - 1)
    elif is_gate_header:
        start = ""
        end = ""
    else:
        start = ""
        end = ""

    ws1.cell(row=r, column=1, value=no)
    ws1.cell(row=r, column=2, value=phase)
    ws1.cell(row=r, column=3, value=name.strip() if name else "")
    ws1.cell(row=r, column=4, value=duration if isinstance(duration, int) else "")
    ws1.cell(row=r, column=5, value=start if isinstance(start, date) else "")
    ws1.cell(row=r, column=6, value=end if isinstance(end, date) else "")
    ws1.cell(row=r, column=7, value=owner)
    ws1.cell(row=r, column=8, value="Not Started")
    ws1.cell(row=r, column=9, value=0 if is_sub_task else "")
    ws1.cell(row=r, column=10, value=risk)
    ws1.cell(row=r, column=11, value=deps)
    ws1.cell(row=r, column=12, value=gate)
    ws1.cell(row=r, column=13, value=remarks)
    ws1.cell(row=r, column=14, value="")

    # Styling
    if is_gate_header and phase:
        fill = GATE_FILL
        font = GATE_FONT
        gate_rows.append(r)
    elif phase and phase in PHASE_FILLS:
        fill = PHASE_FILLS[phase]
        font = Font(name="Microsoft YaHei", size=10, bold=True if is_gate_header else False)
    else:
        fill = None
        font = NORMAL_FONT

    for c in range(1, 15):
        cell = ws1.cell(row=r, column=c)
        apply_cell_style(cell, font, fill, CENTER_ALIGN if c != 3 else LEFT_ALIGN, THIN_BORDER)

    # Date formatting
    if isinstance(start, date):
        ws1.cell(row=r, column=5).number_format = "YYYY-MM-DD"
    if isinstance(end, date):
        ws1.cell(row=r, column=6).number_format = "YYYY-MM-DD"

    # Update current_date for next task
    if is_sub_task and isinstance(duration, int):
        current_date = end + timedelta(days=1)
    elif is_gate_header and isinstance(start, str):
        pass  # gate headers don't advance date

# Data validations
status_dv = DataValidation(type="list", formula1='"Not Started,In Progress,Completed,On Hold,Blocked,Cancelled"')
status_dv.error = "Please select a valid status"
status_dv.errorTitle = "Invalid Status"
ws1.add_data_validation(status_dv)
for r in range(4, 4 + len(tasks)):
    status_dv.add(ws1.cell(row=r, column=8))

risk_dv = DataValidation(type="list", formula1='"Low,Medium,High,Critical"')
ws1.add_data_validation(risk_dv)
for r in range(4, 4 + len(tasks)):
    risk_dv.add(ws1.cell(row=r, column=10))

# Freeze panes
ws1.freeze_panes = "A4"
ws1.auto_filter.ref = f"A3:N{3 + len(tasks)}"


# ═══════════════════════════════════════════════════════════════
# Sheet 2: Material L/T Tracker (物料长周期跟踪)
# ═══════════════════════════════════════════════════════════════
ws2 = wb.create_sheet("Material LT Tracker")
ws2.sheet_properties.tabColor = "4472C4"

mat_headers = ["No.", "物料类别\nMaterial Category", "物料描述\nDescription",
               "规格型号\nSpec", "供应商\nSupplier", "标准L/T\n(周)",
               "下单日期\nOrder Date", "预计到货\nETA", "实际到货\nActual",
               "状态\nStatus", "备注\nRemarks"]
mat_widths = [6, 16, 20, 16, 14, 10, 14, 14, 14, 12, 20]
for i, w in enumerate(mat_widths):
    ws2.column_dimensions[get_column_letter(i + 1)].width = w

ws2.merge_cells("A1:K1")
ws2["A1"].value = "Material Long Lead-Time Tracker — 物料长周期跟踪表"
apply_cell_style(ws2["A1"], Font(name="Microsoft YaHei", size=14, bold=True, color="4472C4"),
                 None, Alignment(horizontal="center", vertical="center"))

for col_idx, h in enumerate(mat_headers, 1):
    cell = ws2.cell(row=2, column=col_idx, value=h)
    apply_cell_style(cell, HEADER_FONT, PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid"),
                     CENTER_ALIGN, THIN_BORDER)
ws2.row_dimensions[2].height = 36

materials = [
    ("1", "LCD面板", "15.6\" FHD IPS", "LP156WFC-SPK1", "BOE/CSOT", 18, "", "", "", "", "关键物料"),
    ("2", "LCD面板", "14\" 2.8K OLED", "LP140WU1-SPB1", "Samsung/BOE", 18, "", "", "", "", "如OLED则更长"),
    ("3", "模具", "A壳模具 T0-T5", "定制", "模具厂", 18, "", "", "", "", "16-20周"),
    ("4", "模具", "D壳模具 T0-T5", "定制", "模具厂", 18, "", "", "", "", ""),
    ("5", "模具", "C壳模具 T0-T5", "定制", "模具厂", 16, "", "", "", "", ""),
    ("6", "定制IC", "主控芯片", "定制SKU", "IC供应商", 16, "", "", "", "", "14-18周"),
    ("7", "机壳", "CNC铝合金A壳", "定制", "CNC厂", 10, "", "", "", "", "8-12周"),
    ("8", "机壳", "冲压D壳", "定制", "冲压厂", 10, "", "", "", "", ""),
    ("9", "转轴", "360°转轴", "定制SKU", "转轴厂", 12, "", "", "", "", "10-14周"),
    ("10", "键盘", "背光键盘", "定制SKU", "键盘厂", 10, "", "", "", "", "8-10周"),
    ("11", "电池模组", "72Wh锂电池", "定制SKU", "电池厂", 10, "", "", "", "", "8-12周"),
    ("12", "散热模组", "双风扇+热管", "定制SKU", "散热厂", 8, "", "", "", "", "6-8周"),
    ("13", "PCB", "主板PCB", "定制SKU", "PCB厂", 4, "", "", "", "", "4-6周"),
    ("14", "连接器", "板对板连接器", "标准件", "Molex/TE", 6, "", "", "", "", "标准件"),
    ("15", "包装", "彩盒+说明书", "定制", "包装厂", 4, "", "", "", "", "4周"),
]

for row_idx, mat in enumerate(materials):
    r = row_idx + 3
    for col_idx, val in enumerate(mat):
        cell = ws2.cell(row=r, column=col_idx + 1, value=val)
        apply_cell_style(cell, NORMAL_FONT, None, CENTER_ALIGN if col_idx not in [2, 3, 10] else LEFT_ALIGN, THIN_BORDER)

mat_status_dv = DataValidation(type="list", formula1='"待下单,已下单,生产中,已发货,已到货,延迟,取消"')
ws2.add_data_validation(mat_status_dv)
for r in range(3, 3 + len(materials)):
    mat_status_dv.add(ws2.cell(row=r, column=10))

ws2.freeze_panes = "A3"
ws2.auto_filter.ref = f"A2:K{2 + len(materials)}"


# ═══════════════════════════════════════════════════════════════
# Sheet 3: Risk Register (风险登记表)
# ═══════════════════════════════════════════════════════════════
ws3 = wb.create_sheet("Risk Register")
ws3.sheet_properties.tabColor = "FF6600"

risk_headers = ["ID", "风险描述\nRisk Description", "影响阶段\nImpact Phase",
                "严重度\nSeverity", "概率\nProbability", "风险等级\nRisk Level",
                "缓解措施\nMitigation", "责任人\nOwner", "状态\nStatus",
                "更新日期\nUpdate Date"]
risk_widths = [8, 30, 12, 10, 10, 10, 30, 12, 12, 14]
for i, w in enumerate(risk_widths):
    ws3.column_dimensions[get_column_letter(i + 1)].width = w

ws3.merge_cells("A1:J1")
ws3["A1"].value = "NPI Risk Register — NPI风险登记表"
apply_cell_style(ws3["A1"], Font(name="Microsoft YaHei", size=14, bold=True, color="FF6600"),
                 None, Alignment(horizontal="center", vertical="center"))

for col_idx, h in enumerate(risk_headers, 1):
    cell = ws3.cell(row=2, column=col_idx, value=h)
    apply_cell_style(cell, HEADER_FONT, PatternFill(start_color="FF6600", end_color="FF6600", fill_type="solid"),
                     CENTER_ALIGN, THIN_BORDER)
ws3.row_dimensions[2].height = 36

risks = [
    ("R001", "面板L/T超期导致EVT延迟", "PD3-EVT", "High", "Medium", "High",
     "提前下单备料，准备替代面板方案", "TPM", "Open", ""),
    ("R002", "模具修模次数超预期", "PD3-PD5", "High", "Medium", "High",
     "DFM评审严格把控，预留修模缓冲", "ME工程师", "Open", ""),
    ("R003", "关键IC缺货或停产", "PD2-PD6", "Critical", "Low", "Medium",
     "备选料号评估，安全库存策略", "物料计划", "Open", ""),
    ("R004", "DVT可靠性测试不通过", "PD4-DVT", "High", "Medium", "High",
     "设计阶段提前验证，预测试", "测试工程师", "Open", ""),
    ("R005", "SIT软件兼容性问题", "PD4-SIT", "Medium", "High", "High",
     "提前与SW团队对齐测试计划", "SIT团队", "Open", ""),
    ("R006", "工厂假期影响排程", "全阶段", "Medium", "High", "High",
     "排程中预留假期缓冲，提前备料", "TPM经理", "Open", ""),
    ("R007", "ODM沟通效率低导致延迟", "全阶段", "Medium", "Medium", "Medium",
     "建立周例会机制，明确SLA", "TPM", "Open", ""),
    ("R008", "ECO频繁变更影响BOM稳定性", "PD3-PD5", "Medium", "Medium", "Medium",
     "ECO评审机制，变更影响分析", "TPM", "Open", ""),
]

for row_idx, risk in enumerate(risks):
    r = row_idx + 3
    for col_idx, val in enumerate(risk):
        cell = ws3.cell(row=r, column=col_idx + 1, value=val)
        align = LEFT_ALIGN if col_idx in [1, 6] else CENTER_ALIGN
        apply_cell_style(cell, NORMAL_FONT, None, align, THIN_BORDER)

    # Color-code risk level
    risk_level = risk[5]
    risk_cell = ws3.cell(row=r, column=6)
    if risk_level == "High":
        risk_cell.fill = PatternFill(start_color="FF9999", end_color="FF9999", fill_type="solid")
    elif risk_level == "Critical":
        risk_cell.fill = PatternFill(start_color="FF0000", end_color="FF0000", fill_type="solid")
        risk_cell.font = Font(name="Microsoft YaHei", size=10, bold=True, color="FFFFFF")
    elif risk_level == "Medium":
        risk_cell.fill = PatternFill(start_color="FFD966", end_color="FFD966", fill_type="solid")

ws3.freeze_panes = "A3"
ws3.auto_filter.ref = f"A2:J{2 + len(risks)}"


# ═══════════════════════════════════════════════════════════════
# Sheet 4: SIT Test Plan (SIT测试计划)
# ═══════════════════════════════════════════════════════════════
ws4 = wb.create_sheet("SIT Test Plan")
ws4.sheet_properties.tabColor = "70AD47"

sit_headers = ["No.", "测试类型\nTest Type", "测试项\nTest Item",
               "测试描述\nDescription", "优先级\nPriority",
               "计划开始\nPlan Start", "计划结束\nPlan End",
               "负责人\nOwner", "状态\nStatus", "缺陷数\nDefects"]
sit_widths = [6, 16, 22, 30, 10, 14, 14, 12, 12, 10]
for i, w in enumerate(sit_widths):
    ws4.column_dimensions[get_column_letter(i + 1)].width = w

ws4.merge_cells("A1:J1")
ws4["A1"].value = "SIT Test Plan — SIT系统测试计划"
apply_cell_style(ws4["A1"], Font(name="Microsoft YaHei", size=14, bold=True, color="70AD47"),
                 None, Alignment(horizontal="center", vertical="center"))

for col_idx, h in enumerate(sit_headers, 1):
    cell = ws4.cell(row=2, column=col_idx, value=h)
    apply_cell_style(cell, HEADER_FONT, PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid"),
                     CENTER_ALIGN, THIN_BORDER)
ws4.row_dimensions[2].height = 36

sit_tests = [
    ("1", "功能测试", "USB接口功能", "USB 3.2/Type-C接口功能验证", "P0", "", "", "", "", ""),
    ("2", "功能测试", "HDMI输出", "HDMI 2.1视频输出验证", "P0", "", "", "", "", ""),
    ("3", "功能测试", "Wi-Fi/蓝牙", "无线连接稳定性测试", "P0", "", "", "", "", ""),
    ("4", "功能测试", "摄像头/麦克风", "摄像头画质和麦克风收音", "P1", "", "", "", "", ""),
    ("5", "功能测试", "键盘/触控板", "按键响应和触控板手势", "P0", "", "", "", "", ""),
    ("6", "性能测试", "CPU/GPU性能", "满载性能与降频策略", "P0", "", "", "", "", ""),
    ("7", "性能测试", "内存带宽", "内存读写性能基准", "P1", "", "", "", "", ""),
    ("8", "性能测试", "SSD性能", "SSD顺序/随机读写", "P1", "", "", "", "", ""),
    ("9", "兼容性测试", "OS兼容性", "Windows 11各版本兼容", "P0", "", "", "", "", ""),
    ("10", "兼容性测试", "外设兼容性", "Lenovo/第三方外设", "P1", "", "", "", "", ""),
    ("11", "兼容性测试", "Dock兼容性", "ThinkPad USB-C Dock", "P0", "", "", "", "", ""),
    ("12", "可靠性测试", "温湿度循环", "0°C~60°C温湿度循环48h", "P0", "", "", "", "", ""),
    ("13", "可靠性测试", "振动测试", "运输振动模拟", "P1", "", "", "", "", ""),
    ("14", "可靠性测试", "跌落测试", "26方向自由跌落", "P1", "", "", "", "", ""),
    ("15", "可靠性测试", "键盘寿命", "按键500万次寿命", "P2", "", "", "", "", ""),
    ("16", "电源管理", "待机功耗", "S0ix待机功耗", "P0", "", "", "", "", ""),
    ("17", "电源管理", "电池续航", "MobileMark续航测试", "P0", "", "", "", "", ""),
    ("18", "电源管理", "快充测试", "快充协议和充电曲线", "P1", "", "", "", "", ""),
    ("19", "热管理测试", "表面温度", "键盘/掌托表面温度", "P0", "", "", "", "", ""),
    ("20", "热管理测试", "风扇策略", "风扇噪音和散热效率", "P1", "", "", "", "", ""),
    ("21", "EMC测试", "CE/FCC认证", "EMI/EMS合规测试", "P0", "", "", "", "", ""),
    ("22", "音视频测试", "扬声器音质", "Dolby Atmos音效验证", "P1", "", "", "", "", ""),
    ("23", "音视频测试", "显示效果", "色域/亮度/均匀度", "P1", "", "", "", "", ""),
]

for row_idx, test in enumerate(sit_tests):
    r = row_idx + 3
    for col_idx, val in enumerate(test):
        cell = ws4.cell(row=r, column=col_idx + 1, value=val)
        align = LEFT_ALIGN if col_idx in [2, 3] else CENTER_ALIGN
        apply_cell_style(cell, NORMAL_FONT, None, align, THIN_BORDER)

    # Color-code priority
    priority = test[4]
    pri_cell = ws4.cell(row=r, column=5)
    if priority == "P0":
        pri_cell.fill = PatternFill(start_color="FF9999", end_color="FF9999", fill_type="solid")
    elif priority == "P1":
        pri_cell.fill = PatternFill(start_color="FFD966", end_color="FFD966", fill_type="solid")
    elif priority == "P2":
        pri_cell.fill = PatternFill(start_color="D9EAD3", end_color="D9EAD3", fill_type="solid")

ws4.freeze_panes = "A3"
ws4.auto_filter.ref = f"A2:J{2 + len(sit_tests)}"


# ═══════════════════════════════════════════════════════════════
# Sheet 5: Defect Tracker (缺陷跟踪)
# ═══════════════════════════════════════════════════════════════
ws5 = wb.create_sheet("Defect Tracker")
ws5.sheet_properties.tabColor = "C00000"

def_headers = ["ID", "缺陷标题\nTitle", "严重度\nSeverity", "阶段\nPhase",
               "模块\nModule", "负责人\nOwner", "状态\nStatus",
               "发现日期\nFound Date", "修复日期\nFix Date", "Root Cause\n根因分析"]
def_widths = [8, 30, 10, 10, 12, 12, 12, 14, 14, 30]
for i, w in enumerate(def_widths):
    ws5.column_dimensions[get_column_letter(i + 1)].width = w

ws5.merge_cells("A1:J1")
ws5["A1"].value = "Defect Tracker — 缺陷跟踪表"
apply_cell_style(ws5["A1"], Font(name="Microsoft YaHei", size=14, bold=True, color="C00000"),
                 None, Alignment(horizontal="center", vertical="center"))

for col_idx, h in enumerate(def_headers, 1):
    cell = ws5.cell(row=2, column=col_idx, value=h)
    apply_cell_style(cell, HEADER_FONT, PatternFill(start_color="C00000", end_color="C00000", fill_type="solid"),
                     CENTER_ALIGN, THIN_BORDER)
ws5.row_dimensions[2].height = 36

# Sample defects (empty template with examples)
defects = [
    ("BUG-001", "[示例] USB-C充电时蓝屏", "Critical", "EVT", "EE", "", "Open", "", "", ""),
    ("BUG-002", "[示例] 风扇异响", "Major", "EVT", "ME", "", "Investigating", "", "", ""),
    ("BUG-003", "[示例] 键盘背光不均匀", "Minor", "DVT", "ME", "", "Open", "", "", ""),
    ("BUG-004", "[示例] A壳缝隙过大", "Cosmetic", "EVT", "ME", "", "Open", "", "", ""),
    ("", "", "", "", "", "", "", "", "", ""),
    ("", "", "", "", "", "", "", "", "", ""),
    ("", "", "", "", "", "", "", "", "", ""),
    ("", "", "", "", "", "", "", "", "", ""),
    ("", "", "", "", "", "", "", "", "", ""),
    ("", "", "", "", "", "", "", "", "", ""),
]

for row_idx, defect in enumerate(defects):
    r = row_idx + 3
    for col_idx, val in enumerate(defect):
        cell = ws5.cell(row=r, column=col_idx + 1, value=val)
        align = LEFT_ALIGN if col_idx in [1, 9] else CENTER_ALIGN
        apply_cell_style(cell, NORMAL_FONT, None, align, THIN_BORDER)

    # Color-code severity
    severity = defect[2]
    sev_cell = ws5.cell(row=r, column=3)
    if severity == "Critical":
        sev_cell.fill = PatternFill(start_color="FF0000", end_color="FF0000", fill_type="solid")
        sev_cell.font = Font(name="Microsoft YaHei", size=10, bold=True, color="FFFFFF")
    elif severity == "Major":
        sev_cell.fill = PatternFill(start_color="FF6600", end_color="FF6600", fill_type="solid")
        sev_cell.font = Font(name="Microsoft YaHei", size=10, bold=True, color="FFFFFF")
    elif severity == "Minor":
        sev_cell.fill = PatternFill(start_color="FFD966", end_color="FFD966", fill_type="solid")
    elif severity == "Cosmetic":
        sev_cell.fill = PatternFill(start_color="D9EAD3", end_color="D9EAD3", fill_type="solid")

def_status_dv = DataValidation(type="list",
    formula1='"Open,Investigating,Root Cause Found,Fix Implemented,Verified,Closed,Rejected,Deferred"')
ws5.add_data_validation(def_status_dv)
for r in range(3, 3 + len(defects)):
    def_status_dv.add(ws5.cell(row=r, column=7))

ws5.freeze_panes = "A3"
ws5.auto_filter.ref = f"A2:J{2 + len(defects)}"


# ═══════════════════════════════════════════════════════════════
# Sheet 6: Gate Review Checklist (评审门检查表)
# ═══════════════════════════════════════════════════════════════
ws6 = wb.create_sheet("Gate Review")
ws6.sheet_properties.tabColor = "7030A0"

gate_headers = ["Gate", "评审项目\nReview Item", "要求\nRequirement",
                "输出物\nDeliverable", "评审结果\nResult",
                "负责人\nOwner", "备注\nRemarks"]
gate_widths = [8, 24, 30, 24, 12, 12, 20]
for i, w in enumerate(gate_widths):
    ws6.column_dimensions[get_column_letter(i + 1)].width = w

ws6.merge_cells("A1:G1")
ws6["A1"].value = "Gate Review Checklist — 评审门检查表"
apply_cell_style(ws6["A1"], Font(name="Microsoft YaHei", size=14, bold=True, color="7030A0"),
                 None, Alignment(horizontal="center", vertical="center"))

for col_idx, h in enumerate(gate_headers, 1):
    cell = ws6.cell(row=2, column=col_idx, value=h)
    apply_cell_style(cell, HEADER_FONT, PatternFill(start_color="7030A0", end_color="7030A0", fill_type="solid"),
                     CENTER_ALIGN, THIN_BORDER)
ws6.row_dimensions[2].height = 36

gates = [
    ("Gate 0", "项目可行性", "MRD/PRD完成，市场分析充分", "MRD/PRD文档", "", "产品经理", ""),
    ("Gate 0", "资源确认", "团队人员到位，预算批准", "项目章程", "", "TPM经理", ""),
    ("Gate 0", "供应商评估", "ODM/OEM供应商确定", "供应商选择报告", "", "TPM经理", ""),

    ("Gate 1", "设计方案", "ID/EE/ME方案完成", "设计规格书", "", "各设计负责人", ""),
    ("Gate 1", "排程确认", "78周Master Schedule发布", "Master Schedule", "", "TPM经理", ""),
    ("Gate 1", "风险管理", "风险清单和缓解计划", "风险登记表", "", "TPM经理", ""),

    ("Gate 2", "设计完成", "原理图/PCB/结构设计完成", "Gerber/3D模型", "", "EE/ME工程师", ""),
    ("Gate 2", "模具启动", "T0开模启动确认", "模具进度表", "", "模具工程师", ""),
    ("Gate 2", "物料计划", "长周期物料下单确认", "BOM/PO", "", "物料计划", ""),

    ("Gate 3", "EVT结果", "EVT试产通过，问题整改完成", "EVT报告", "", "TPM", ""),
    ("Gate 3", "治具验证", "治具制作完成并验证通过", "治具验证报告", "", "治具工程师", ""),

    ("Gate 4", "DVT结果", "DVT验证测试通过", "DVT测试报告", "", "测试工程师", ""),
    ("Gate 4", "可靠性", "可靠性测试通过", "可靠性报告", "", "可靠性实验室", ""),
    ("Gate 4", "SIT Entry", "SIT测试条件满足", "SIT Entry Checklist", "", "SIT经理", ""),

    ("Gate 5", "PVT结果", "PVT良率达标(>95%)", "PVT报告", "", "质量工程师", ""),
    ("Gate 5", "产线能力", "产线UPH达标", "产线能力报告", "", "IE工程师", ""),

    ("Gate 6", "量产批准", "所有验证通过，BOM锁定", "量产批准书", "", "TPM经理", ""),
    ("Gate 6", "移交完成", "SOP终版确认，项目移交", "移交文档", "", "TPM经理", ""),
]

for row_idx, gate in enumerate(gates):
    r = row_idx + 3
    for col_idx, val in enumerate(gate):
        cell = ws6.cell(row=r, column=col_idx + 1, value=val)
        align = LEFT_ALIGN if col_idx in [1, 2, 3, 6] else CENTER_ALIGN
        apply_cell_style(cell, NORMAL_FONT, None, align, THIN_BORDER)

gate_result_dv = DataValidation(type="list", formula1='"Pass,Fail,Conditional Pass,Pending"')
ws6.add_data_validation(gate_result_dv)
for r in range(3, 3 + len(gates)):
    gate_result_dv.add(ws6.cell(row=r, column=5))

ws6.freeze_panes = "A3"


# ═══════════════════════════════════════════════════════════════
# Sheet 7: Weekly Report Template (周报模板)
# ═══════════════════════════════════════════════════════════════
ws7 = wb.create_sheet("Weekly Report")
ws7.sheet_properties.tabColor = "00B0F0"

ws7.merge_cells("A1:F1")
ws7["A1"].value = "NPI Weekly Status Report — NPI周报"
apply_cell_style(ws7["A1"], Font(name="Microsoft YaHei", size=14, bold=True, color="00B0F0"),
                 None, Alignment(horizontal="center", vertical="center"))

report_fields = [
    ("项目名称:", "", "报告人:", ""),
    ("报告周期:", "YYYY-WXX (周一~周日)", "日期:", ""),
    ("当前阶段:", "", "整体进度:", ""),
    ("", "", "", ""),
    ("本周完成:", "", "", ""),
    ("  1.", "", "", ""),
    ("  2.", "", "", ""),
    ("  3.", "", "", ""),
    ("", "", "", ""),
    ("下周计划:", "", "", ""),
    ("  1.", "", "", ""),
    ("  2.", "", "", ""),
    ("  3.", "", "", ""),
    ("", "", "", ""),
    ("风险/问题:", "", "", ""),
    ("  1.", "", "严重度:", ""),
    ("  2.", "", "严重度:", ""),
    ("", "", "", ""),
    ("需要支持:", "", "", ""),
    ("", "", "", ""),
    ("关键指标:", "", "", ""),
    ("  整体进度:", "%", "Bug总数:", ""),
    ("  Critical Bug:", "", "Major Bug:", ""),
    ("  良率:", "%", "目标良率:", "95%"),
]

for row_idx, fields in enumerate(report_fields):
    r = row_idx + 2
    for col_idx, val in enumerate(fields):
        cell = ws7.cell(row=r, column=col_idx + 1, value=val)
        is_label = col_idx % 2 == 0 and val and val.endswith(":")
        if is_label:
            apply_cell_style(cell, Font(name="Microsoft YaHei", size=10, bold=True), None, LEFT_ALIGN)
        else:
            apply_cell_style(cell, NORMAL_FONT, None, LEFT_ALIGN)

ws7.column_dimensions["A"].width = 14
ws7.column_dimensions["B"].width = 40
ws7.column_dimensions["C"].width = 14
ws7.column_dimensions["D"].width = 20


# ── Save ──
output_path = "/Users/wangxiao/project/tpm-pilot/seed-data/lenovo/NPI_Master_Schedule_Template.xlsx"
wb.save(output_path)
print(f"NPI Excel template saved to: {output_path}")
