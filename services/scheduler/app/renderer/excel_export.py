"""Export schedule to Excel format"""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference
from io import BytesIO


HEADER_FILL = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True, size=11)
CRITICAL_FILL = PatternFill(start_color="FDECEA", end_color="FDECEA", fill_type="solid")
CRITICAL_FONT = Font(color="C0392B", bold=True)
MILESTONE_FILL = PatternFill(start_color="D5F5E3", end_color="D5F5E3", fill_type="solid")
THIN_BORDER = Border(
    left=Side(style="thin"), right=Side(style="thin"),
    top=Side(style="thin"), bottom=Side(style="thin"),
)
CENTER = Alignment(horizontal="center", vertical="center")
LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)


def export_schedule_to_excel(schedule: dict, buf: BytesIO):
    """Export a schedule to Excel workbook"""
    wb = Workbook()

    # Sheet 1: Task list
    ws = wb.active
    ws.title = "排程任务"

    headers = [
        "序号", "任务名称", "阶段", "开始日期", "结束日期",
        "工期(天)", "前置任务", "负责人", "资源", "关键路径", "里程碑", "备注"
    ]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = CENTER
        cell.border = THIN_BORDER

    for row, task in enumerate(schedule.get("tasks", []), 2):
        values = [
            row - 1,
            task["name"],
            task.get("phase", ""),
            task["start_date"],
            task["end_date"],
            task["duration_days"],
            ", ".join(task.get("dependencies", [])),
            ", ".join(task.get("assignees", [])),
            task.get("resource", ""),
            "是" if task.get("is_critical") else "",
            "是" if task.get("is_milestone") else "",
            task.get("notes", ""),
        ]
        for col, val in enumerate(values, 1):
            cell = ws.cell(row=row, column=col, value=val)
            cell.alignment = CENTER if col <= 6 else LEFT
            cell.border = THIN_BORDER

            if task.get("is_critical"):
                cell.font = CRITICAL_FONT
                if col == 1:
                    cell.fill = CRITICAL_FILL
            if task.get("is_milestone") and col == 1:
                cell.fill = MILESTONE_FILL

    # Auto column widths
    for col in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 40)

    # Sheet 2: Summary
    ws2 = wb.create_sheet("项目概览")
    summary_data = [
        ("项目名称", schedule.get("name", "")),
        ("产品线", schedule.get("product_line", "")),
        ("截止日期", schedule.get("deadline", "")),
        ("开始日期", schedule.get("start_date", "")),
        ("总工期(天)", schedule.get("total_days", 0)),
        ("任务总数", len(schedule.get("tasks", []))),
        ("关键路径任务", sum(1 for t in schedule.get("tasks", []) if t.get("is_critical"))),
        ("里程碑", sum(1 for t in schedule.get("tasks", []) if t.get("is_milestone"))),
    ]
    for row, (key, val) in enumerate(summary_data, 1):
        ws2.cell(row=row, column=1, value=key).font = Font(bold=True)
        ws2.cell(row=row, column=2, value=val)
    ws2.column_dimensions["A"].width = 20
    ws2.column_dimensions["B"].width = 40

    # Sheet 3: Phase summary
    ws3 = wb.create_sheet("阶段汇总")
    phase_headers = ["阶段", "任务数", "总工期", "开始日期", "结束日期"]
    for col, h in enumerate(phase_headers, 1):
        cell = ws3.cell(row=1, column=col, value=h)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = CENTER

    phases = _group_by_phase(schedule.get("tasks", []))
    for row, (phase, tasks) in enumerate(phases.items(), 2):
        starts = [t["start_date"] for t in tasks]
        ends = [t["end_date"] for t in tasks]
        ws3.cell(row=row, column=1, value=phase)
        ws3.cell(row=row, column=2, value=len(tasks))
        ws3.cell(row=row, column=3, value=sum(t["duration_days"] for t in tasks))
        ws3.cell(row=row, column=4, value=min(starts))
        ws3.cell(row=row, column=5, value=max(ends))

    wb.save(buf)


def _group_by_phase(tasks: list[dict]) -> dict[str, list[dict]]:
    groups: dict[str, list[dict]] = {}
    for t in tasks:
        phase = t.get("phase", "未分类")
        groups.setdefault(phase, []).append(t)
    return groups
