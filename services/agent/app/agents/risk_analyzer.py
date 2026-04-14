"""Design Risk Analyzer Agent"""
from app.llm.provider import LLMProvider
from app.prompts.loader import load_prompt


class DesignRiskAnalyzer:
    """Analyzes design risks across structural, thermal, reliability, EMC dimensions"""

    def __init__(self, llm: LLMProvider):
        self.llm = llm
        self.system_prompt = load_prompt("risk_analysis")

    async def analyze(
        self,
        design_description: str,
        product_line: str,
        product_model: str,
        risk_types: list[str] | None = None,
        kb_results: list | None = None,
    ) -> dict:
        """Analyze design risks"""
        kb_context = self._format_kb(kb_results) if kb_results else "无历史参考"

        user_prompt = f"""请分析以下设计方案的风险。

产品线: {product_line}
产品型号: {product_model}
设计描述: {design_description}
分析维度: {', '.join(risk_types or ['structural', 'thermal', 'reliability'])}

历史参考:
{kb_context}

请输出JSON:
{{
  "risks": [
    {{
      "risk_type": "structural/thermal/reliability/emc",
      "title": "风险标题",
      "description": "详细描述",
      "severity": "high/medium/low",
      "probability": "high/medium/low",
      "impact": "影响描述",
      "suggested_actions": ["行动1", "行动2"],
      "based_on_history": ["参考的历史风险"]
    }}
  ],
  "overall_assessment": "整体评估",
  "key_concerns": ["关注点1", "关注点2"]
}}"""

        return await self.llm.chat(
            system=self.system_prompt,
            user=user_prompt,
            response_format="json",
        )

    def _format_kb(self, results: list) -> str:
        return "\n---\n".join(r.get("content", "")[:300] for r in results[:3])
