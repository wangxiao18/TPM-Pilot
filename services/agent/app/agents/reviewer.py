"""Schedule Reviewer Agent - validates generated schedules"""
from app.llm.provider import LLMProvider
from app.prompts.loader import load_prompt


class ScheduleReviewer:
    """Reviews generated schedules for reasonableness"""

    def __init__(self, llm: LLMProvider):
        self.llm = llm
        self.system_prompt = load_prompt("review")

    async def review(
        self,
        tasks: dict,
        deadline: str,
        project_type: str,
    ) -> dict:
        """Review a schedule and approve or suggest changes"""
        task_list = tasks.get("tasks", []) if isinstance(tasks, dict) else tasks

        user_prompt = f"""请审核以下排程方案是否合理。

项目类型: {project_type}
截止日期: {deadline}

任务列表:
{self._format_tasks(task_list)}

请输出JSON:
{{
  "approved": true/false,
  "score": 1-10,
  "notes": "审核意见",
  "issues": ["问题1", "问题2"],
  "suggested_tasks": [如果有修改建议，输出修改后的完整任务列表]
}}

审核标准:
1. 总工期是否在合理范围内
2. 依赖关系是否正确
3. 是否有明显的资源冲突
4. 关键路径是否合理
5. 里程碑节点是否遗漏"""

        return await self.llm.chat(
            system=self.system_prompt,
            user=user_prompt,
            response_format="json",
            temperature=0.1,
        )

    def _format_tasks(self, tasks: list) -> str:
        lines = []
        for t in tasks:
            deps = ", ".join(t.get("dependencies", []))
            lines.append(
                f"- [{t['id']}] {t['name']} | {t.get('start_date', '?')}→{t.get('end_date', '?')} | "
                f"{t['duration_days']}天 | 前置:{deps}"
            )
        return "\n".join(lines)
