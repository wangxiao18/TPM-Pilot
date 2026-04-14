"""Critical path analysis"""
from datetime import date


def analyze_critical_path(scheduled_tasks: list[dict]) -> dict:
    """
    Analyze and return critical path information.

    Returns:
        {
            "critical_tasks": [...],
            "total_float": 0,
            "critical_path_length": N,
            "risk_tasks": [...]  # tasks with very small float
        }
    """
    task_map = {t["id"]: t for t in scheduled_tasks}

    # Calculate latest start for each task (backward pass)
    latest_start: dict[str, date] = {}
    for task in scheduled_tasks:
        latest_start[task["id"]] = date.fromisoformat(task["start_date"])

    for task in reversed(scheduled_tasks):
        predecessors = [
            t for t in scheduled_tasks
            if task["id"] in t.get("dependencies", [])
        ]
        if predecessors:
            min_end = min(
                latest_start[p["id"]] for p in predecessors
            )
            latest_start[task["id"]] = min_end - __import__("datetime").timedelta(
                days=task["duration_days"]
            )

    # Calculate float for each task
    critical_tasks = []
    risk_tasks = []

    for task in scheduled_tasks:
        actual_start = date.fromisoformat(task["start_date"])
        latest = latest_start[task["id"]]
        float_days = (latest - actual_start).days

        task["float_days"] = float_days
        if float_days <= 0:
            task["is_critical"] = True
            critical_tasks.append(task)
        elif float_days <= 3:
            risk_tasks.append(task)

    return {
        "critical_tasks": [t["id"] for t in critical_tasks],
        "critical_path_length": len(critical_tasks),
        "risk_tasks": [t["id"] for t in risk_tasks],
        "total_critical_duration": sum(
            t["duration_days"] for t in critical_tasks
        ),
    }
