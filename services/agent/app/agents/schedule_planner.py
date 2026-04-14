"""Schedule Planner Agent - plans dependencies and resource allocation"""
from app.llm.provider import LLMProvider
from app.prompts.loader import load_prompt


class SchedulePlanner:
    """Plans task dependencies, resource allocation, and assignment"""

    def __init__(self, llm: LLMProvider):
        self.llm = llm
        self.system_prompt = load_prompt("schedule_plan")

    async def plan(
        self,
        tasks: dict,
        project_type: str,
        product_line: str,
        constraints: dict | None = None,
    ) -> dict:
        """Refine task dependencies and resource allocation"""
        task_list = tasks.get("tasks", []) if isinstance(tasks, dict) else tasks

        user_prompt = f"""请审核并优化以下任务分解方案，确保依赖关系和资源分配合理。

项目类型: {project_type}
产品线: {product_line}
约束条件: {constraints or '无特殊约束'}

任务列表:
{self._format_tasks(task_list)}

请输出优化后的JSON:
{{
  "tasks": [优化后的任务列表，格式同输入],
  "optimization_notes": "做了哪些优化"
}}

优化重点:
1. 依赖关系是否合理（不能有循环依赖）
2. 并行任务是否最大化
3. 资源分配是否有冲突
4. 关键里程碑是否标注"""

        return await self.llm.chat(
            system=self.system_prompt,
            user=user_prompt,
            response_format="json",
            temperature=0.2,
        )

    def _format_tasks(self, tasks: list) -> str:
        lines = []
        for t in tasks:
            deps = ", ".join(t.get("dependencies", []))
            assignees = ", ".join(t.get("assignees", []))
            lines.append(
                f"- [{t['id']}] {t['name']} | 阶段:{t.get('phase', '')} | "
                f"工期:{t['duration_days']}天 | 前置:{deps} | 负责:{assignees}"
            )
        return "\n".join(lines)
