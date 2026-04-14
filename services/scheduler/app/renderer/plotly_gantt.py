"""Interactive Gantt chart rendering with Plotly"""
import json
import plotly.graph_objects as go
import plotly.express as px


PHASE_COLORS = {
    "项目启动": "#4CAF50",
    "工程准备": "#2196F3",
    "试产准备": "#FF9800",
    "试产执行": "#F44336",
    "量产爬坡": "#9C27B0",
    "量产移交": "#607D8B",
    "设计验证": "#00BCD4",
    "ECN变更": "#FF5722",
}

DEFAULT_COLOR = "#3F51B5"


def generate_gantt_html(schedule: dict, width: int = 1400, height: int = 600) -> str:
    """Generate interactive Gantt chart as HTML string"""
    tasks = schedule.get("tasks", [])
    if not tasks:
        return "<p>No tasks to display</p>"

    phases = list({t.get("phase", "") for t in tasks if t.get("phase")})
    color_palette = px.colors.qualitative.Set2
    color_map = {p: color_palette[i % len(color_palette)] for i, p in enumerate(phases)}

    fig = go.Figure()

    for task in tasks:
        phase = task.get("phase", "")
        color = color_map.get(phase, DEFAULT_COLOR)

        is_critical = task.get("is_critical", False)
        line_width = 3 if is_critical else 0
        line_color = "#D32F2F" if is_critical else color

        fig.add_trace(go.Bar(
            x=[task["duration_days"]],
            y=[task["name"]],
            base=[task["start_date"]],
            orientation="h",
            marker_color=color,
            marker_line_width=line_width,
            marker_line_color=line_color,
            name=phase,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Start: %{base}<br>"
                "End: %{x}%{base}<br>"
                "Duration: %{x} days<br>"
                "<extra></extra>"
            ),
            showlegend=False,
        ))

    # Deadline line
    deadline = schedule.get("deadline", "")
    if deadline:
        fig.add_vline(
            x=deadline,
            line_dash="dash",
            line_color="red",
            line_width=2,
            annotation_text=f"Deadline: {deadline}",
            annotation_position="top left",
        )

    total_days = schedule.get("total_days", 0)
    fig.update_layout(
        title=(
            f"NPI Schedule — Deadline: {deadline} "
            f"(Total: {total_days} days)"
        ),
        xaxis_title="Date",
        xaxis=dict(type="date", rangeslider=dict(visible=True)),
        yaxis_title="",
        yaxis=dict(autorange="reversed"),
        barmode="stack",
        height=max(height, len(tasks) * 32 + 100),
        width=width,
        legend_title="Phase",
        hovermode="closest",
        template="plotly_white",
    )

    return fig.to_html(full_html=False, include_plotlyjs="cdn")


def generate_gantt_json(schedule: dict) -> dict:
    """Generate Gantt chart data as JSON (for frontend rendering)"""
    tasks = schedule.get("tasks", [])
    phases = list({t.get("phase", "") for t in tasks if t.get("phase")})

    return {
        "title": f"NPI Schedule — Deadline: {schedule.get('deadline', '')}",
        "deadline": schedule.get("deadline", ""),
        "total_days": schedule.get("total_days", 0),
        "phases": phases,
        "tasks": [
            {
                "id": t["id"],
                "name": t["name"],
                "phase": t.get("phase", ""),
                "start": t["start_date"],
                "end": t["end_date"],
                "duration": t["duration_days"],
                "progress": 0,
                "dependencies": t.get("dependencies", []),
                "assignees": t.get("assignees", []),
                "is_critical": t.get("is_critical", False),
                "is_milestone": t.get("is_milestone", False),
                "resource": t.get("resource", ""),
            }
            for t in tasks
        ],
    }
