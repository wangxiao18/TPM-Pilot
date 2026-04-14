"""Export schedule to PowerPoint format"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.enum.text import PP_ALIGN
from io import BytesIO


def export_schedule_to_pptx(schedule: dict, buf: BytesIO):
    """Export a schedule to PowerPoint presentation"""
    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    # ── Slide 1: Title ──
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    tf = slide.shapes.add_textbox(Inches(1), Inches(2.5), Inches(11), Inches(2)).text_frame
    p = tf.paragraphs[0]
    p.text = "NPI 项目排程方案"
    p.font.size = Pt(36)
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER

    p2 = tf.add_paragraph()
    p2.text = f"产品线: {schedule.get('product_line', '')}  |  截止日期: {schedule.get('deadline', '')}  |  总工期: {schedule.get('total_days', 0)}天"
    p2.font.size = Pt(18)
    p2.alignment = PP_ALIGN.CENTER

    # ── Slide 2: Summary ──
    slide2 = prs.slides.add_slide(prs.slide_layouts[6])
    summary_items = [
        f"产品线: {schedule.get('product_line', '')}",
        f"产品型号: {schedule.get('product_model', '')}",
        f"截止日期: {schedule.get('deadline', '')}",
        f"总工期: {schedule.get('total_days', 0)} 天",
        f"任务总数: {len(schedule.get('tasks', []))}",
        f"关键路径任务: {sum(1 for t in schedule.get('tasks', []) if t.get('is_critical'))}",
    ]
    tf2 = slide2.shapes.add_textbox(Inches(1), Inches(0.5), Inches(11), Inches(6)).text_frame
    tf2.word_wrap = True
    for item in summary_items:
        p = tf2.add_paragraph()
        p.text = item
        p.font.size = Pt(20)
        p.space_after = Pt(12)

    # ── Slide 3: Phase overview table ──
    slide3 = prs.slides.add_slide(prs.slide_layouts[6])
    phases = _group_by_phase(schedule.get("tasks", []))

    rows = len(phases) + 1
    cols = 5
    table_shape = slide3.shapes.add_table(
        rows, cols, Inches(0.5), Inches(0.5),
        Inches(12.3), Inches(0.5 * rows),
    )
    table = table_shape.table

    headers = ["阶段", "任务数", "总工期(天)", "开始日期", "结束日期"]
    for i, h in enumerate(headers):
        cell = table.cell(0, i)
        cell.text = h
        cell.text_frame.paragraphs[0].font.bold = True
        cell.text_frame.paragraphs[0].font.size = Pt(11)

    for r, (phase, tasks) in enumerate(phases.items(), 1):
        starts = [t["start_date"] for t in tasks]
        ends = [t["end_date"] for t in tasks]
        table.cell(r, 0).text = phase
        table.cell(r, 1).text = str(len(tasks))
        table.cell(r, 2).text = str(sum(t["duration_days"] for t in tasks))
        table.cell(r, 3).text = min(starts)
        table.cell(r, 4).text = max(ends)

    # ── Slides 4+: Detailed tasks per phase ──
    for phase, tasks in phases.items():
        slide = prs.slides.add_slide(prs.slide_layouts[6])

        # Phase title
        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.2), Inches(12), Inches(0.6))
        p = title_box.text_frame.paragraphs[0]
        p.text = phase
        p.font.size = Pt(24)
        p.font.bold = True

        # Task table
        t_rows = len(tasks) + 1
        t_table = slide.shapes.add_table(
            t_rows, 5, Inches(0.5), Inches(1.0),
            Inches(12.3), Inches(0.4 * t_rows),
        ).table

        t_headers = ["任务名称", "工期(天)", "开始", "结束", "关键路径"]
        for i, h in enumerate(t_headers):
            cell = t_table.cell(0, i)
            cell.text = h
            cell.text_frame.paragraphs[0].font.bold = True
            cell.text_frame.paragraphs[0].font.size = Pt(10)

        for r, task in enumerate(tasks, 1):
            t_table.cell(r, 0).text = task["name"]
            t_table.cell(r, 1).text = str(task["duration_days"])
            t_table.cell(r, 2).text = task["start_date"]
            t_table.cell(r, 3).text = task["end_date"]
            t_table.cell(r, 4).text = "关键路径" if task.get("is_critical") else ""

    prs.save(buf)


def _group_by_phase(tasks: list[dict]) -> dict[str, list[dict]]:
    groups: dict[str, list[dict]] = {}
    for t in tasks:
        phase = t.get("phase", "未分类")
        groups.setdefault(phase, []).append(t)
    return groups
