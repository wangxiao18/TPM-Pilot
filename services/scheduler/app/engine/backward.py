"""Backward scheduling engine - schedules tasks from deadline backwards"""
from datetime import date, timedelta
from typing import Optional


class BackwardScheduler:
    """倒排调度器：从截止日期倒推所有任务"""

    def __init__(self, holidays: Optional[set] = None):
        self.holidays = holidays or set()

    def schedule(
        self,
        tasks: list[dict],
        deadline: str,
        constraints: Optional[dict] = None,
    ) -> dict:
        """
        核心调度入口

        Args:
            tasks: 任务列表，每个任务包含 id, name, duration_days, dependencies, phase, resource
            deadline: 截止日期 YYYY-MM-DD
            constraints: 约束条件 {holidays: [...], workdays_per_week: 5}

        Returns:
            调度结果 {tasks: [...], phases: [...], total_days: int, deadline: str}
        """
        deadline_date = date.fromisoformat(deadline)
        constraints = constraints or {}
        if "holidays" in constraints:
            self.holidays = set(constraints["holidays"])

        # 1. Build dependency graph
        task_map = {t["id"]: t for t in tasks}

        # 2. Topological sort (detect circular dependencies)
        order = self._topological_sort(tasks)

        # 3. Backward scheduling: iterate in reverse topological order
        scheduled = []
        end_dates: dict[str, date] = {}

        for task_id in reversed(order):
            task = task_map[task_id]

            # This task's end date = earliest start date of all successors
            successors = [t["id"] for t in tasks if task_id in t.get("dependencies", [])]
            if successors:
                task_end = min(end_dates[s] for s in successors)
            else:
                task_end = deadline_date

            # Subtract workdays (skip weekends + holidays)
            task_start = self._subtract_workdays(
                task_end, task["duration_days"]
            )

            end_dates[task_id] = task_end
            scheduled.append({
                "id": task["id"],
                "name": task["name"],
                "phase": task.get("phase", ""),
                "start_date": task_start.isoformat(),
                "end_date": task_end.isoformat(),
                "duration_days": task["duration_days"],
                "dependencies": task.get("dependencies", []),
                "assignees": task.get("assignees", []),
                "resource": task.get("resource", ""),
                "is_critical": False,
                "is_milestone": task.get("duration_days", 0) == 0,
            })

        # 4. Mark critical path
        scheduled = self._mark_critical_path(scheduled, tasks)

        # 5. Calculate total project duration
        earliest_start = min(
            date.fromisoformat(s["start_date"]) for s in scheduled
        )
        total_days = (deadline_date - earliest_start).days

        phases = list({s["phase"] for s in scheduled if s["phase"]})

        return {
            "deadline": deadline,
            "total_days": total_days,
            "start_date": earliest_start.isoformat(),
            "tasks": scheduled,
            "phases": phases,
        }

    def _topological_sort(self, tasks: list[dict]) -> list[str]:
        """Kahn's algorithm for topological sorting"""
        in_degree = {t["id"]: 0 for t in tasks}
        adj: dict[str, list[str]] = {t["id"]: [] for t in tasks}

        for t in tasks:
            for dep in t.get("dependencies", []):
                if dep in adj:
                    adj[dep].append(t["id"])
                    in_degree[t["id"]] += 1

        queue = [tid for tid, d in in_degree.items() if d == 0]
        order = []

        while queue:
            node = queue.pop(0)
            order.append(node)
            for neighbor in adj[node]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)

        if len(order) != len(tasks):
            raise ValueError("Circular dependency detected in tasks")

        return order

    def _subtract_workdays(self, end_date: date, days: int) -> date:
        """Subtract N workdays from a date, skipping weekends and holidays"""
        current = end_date
        remaining = days
        while remaining > 0:
            current -= timedelta(days=1)
            if current.weekday() >= 5:  # Saturday=5, Sunday=6
                continue
            if current.isoformat() in self.holidays:
                continue
            remaining -= 1
        return current

    def _mark_critical_path(
        self, scheduled: list[dict], tasks: list[dict]
    ) -> list[dict]:
        """Mark tasks on the critical path (zero float time)"""
        task_map = {s["id"]: s for s in scheduled}

        # Forward pass: calculate earliest start for each task
        earliest_start: dict[str, date] = {}
        for s in scheduled:
            deps = s.get("dependencies", [])
            if not deps:
                earliest_start[s["id"]] = date.fromisoformat(s["start_date"])
            else:
                earliest_start[s["id"]] = max(
                    date.fromisoformat(task_map[d]["end_date"])
                    for d in deps
                    if d in task_map
                )

        # Mark critical: actual start == earliest start
        for s in scheduled:
            actual = date.fromisoformat(s["start_date"])
            s["is_critical"] = (actual == earliest_start.get(s["id"]))

        return scheduled
