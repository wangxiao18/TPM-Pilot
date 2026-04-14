"""Task Decomposer Agent - breaks down projects into task nodes using knowledge base"""
from app.llm.provider import LLMProvider
from app.prompts.loader import load_prompt


class TaskDecomposer:
    """Decomposes NPI projects into task nodes based on knowledge base templates"""

    def __init__(self, llm: LLMProvider):
        self.llm = llm
        self.system_prompt = load_prompt("task_decompose")

    async def decompose(
        self,
        project_type: str,
        product_line: str,
        product_model: str,
        deadline: str,
        kb_results: list | None = None,
    ) -> dict:
        """Decompose a project into structured task nodes"""
        kb_context = self._format_kb_results(kb_results) if kb_results else "无历史参考数据，请基于标准NPI流程生成。"

        user_prompt = f"""请根据以下信息，为NPI项目分解任务节点。

项目类型: {project_type}
产品线: {product_line}
产品型号: {product_model}
截止日期: {deadline}

知识库参考:
{kb_context}

请输出JSON格式:
{{
  "tasks": [
    {{
      "id": "T01",
      "name": "任务名称",
      "phase": "阶段名称",
      "duration_days": 5,
      "dependencies": [],
      "assignees": ["@TPM"],
      "resource": "所需资源",
      "notes": "备注"
    }}
  ],
  "standard_lt_weeks": 78,
  "key_risks": ["风险1", "风险2"],
  "key_milestones": ["里程碑1", "里程碑2"]
}}

要求:
1. 覆盖NPI全流程（项目启动→工程准备→试产准备→试产执行→量产爬坡→量产移交）
2. 标准联想NPI使用78周生命周期
3. 任务粒度3-15天
4. 标注关键路径任务（assignees中包含@TPM的核心任务）
5. 考虑并行作业可能性"""

        return await self.llm.chat(
            system=self.system_prompt,
            user=user_prompt,
            response_format="json",
            temperature=0.3,
        )

    def _format_kb_results(self, results: list) -> str:
        return "\n---\n".join(
            f"[{r.get('filename', '未知')}] {r.get('content', '')[:500]}"
            for r in results[:5]
        )
