"""Root Cause Analyzer Agent"""
from app.llm.provider import LLMProvider
from app.prompts.loader import load_prompt


class RootCauseAnalyzer:
    """Analyzes root causes and generates solution suggestions"""

    def __init__(self, llm: LLMProvider):
        self.llm = llm
        self.system_prompt = load_prompt("root_cause")

    async def analyze(
        self,
        defect_description: str,
        environment: str,
        matched_history: list[dict],
        product_model: str,
    ) -> list[dict]:
        """Analyze potential root causes"""
        history_str = self._format_history(matched_history) if matched_history else "无历史参考"

        user_prompt = f"""请分析以下缺陷的潜在根因。

缺陷描述: {defect_description}
测试环境: {environment}
产品型号: {product_model}

历史相似缺陷:
{history_str}

请输出JSON:
{{
  "root_causes": [
    {{
      "cause": "根因描述",
      "probability": "high/medium/low",
      "evidence": "支持该根因的证据",
      "verification_method": "验证方法"
    }}
  ]
}}"""

        result = await self.llm.chat(
            system=self.system_prompt,
            user=user_prompt,
            response_format="json",
        )
        return result.get("root_causes", [])

    async def suggest_solutions(
        self,
        defect_description: str,
        root_causes: list[dict],
        matched_history: list[dict],
    ) -> list[dict]:
        """Generate solution suggestions based on root causes"""
        causes_str = "\n".join(
            f"- [{c.get('probability', '')}] {c['cause']}" for c in root_causes
        )

        user_prompt = f"""基于根因分析，生成解决方案建议。

缺陷描述: {defect_description}

根因分析:
{causes_str}

请输出JSON:
{{
  "solutions": [
    {{
      "solution": "方案描述",
      "targets_root_cause": "针对的根因",
      "implementation": "实施步骤",
      "risk": "方案风险",
      "priority": "high/medium/low"
    }}
  ],
  "verification_plan": {{
    "test_type": "A/B测试/可靠性测试/...",
    "steps": ["步骤1", "步骤2"],
    "success_criteria": "成功标准",
    "estimated_duration_days": 7
  }}
}}"""

        result = await self.llm.chat(
            system=self.system_prompt,
            user=user_prompt,
            response_format="json",
        )
        return result

    def _format_history(self, matches: list[dict]) -> str:
        lines = []
        for m in matches[:3]:
            lines.append(
                f"缺陷: {m.get('historical_defect', '')}\n"
                f"根因: {m.get('root_cause', '')}\n"
                f"方案: {m.get('solution', '')}\n"
                f"相似度: {m.get('similarity', 0)}"
            )
        return "\n---\n".join(lines)
