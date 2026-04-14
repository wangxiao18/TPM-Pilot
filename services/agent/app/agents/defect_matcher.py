"""Defect History Matcher Agent"""
from app.llm.provider import LLMProvider
from app.prompts.loader import load_prompt


class DefectHistoryMatcher:
    """Matches current defects against historical defect database"""

    def __init__(self, llm: LLMProvider):
        self.llm = llm
        self.system_prompt = load_prompt("defect_match")

    async def match(
        self,
        description: str,
        product_line: str,
        kb_results: list | None = None,
    ) -> list[dict]:
        """Find similar historical defects"""
        kb_context = self._format_kb(kb_results) if kb_results else "无历史缺陷记录"

        user_prompt = f"""请从历史缺陷库中匹配与当前缺陷相似的案例。

当前缺陷描述: {description}
产品线: {product_line}

历史缺陷库:
{kb_context}

请输出JSON:
{{
  "matches": [
    {{
      "similarity": 0.85,
      "historical_defect": "历史缺陷标题",
      "description": "历史缺陷描述",
      "root_cause": "历史根因",
      "solution": "历史解决方案",
      "relevance": "相关性说明"
    }}
  ],
  "confidence": 0.0-1.0
}}"""

        result = await self.llm.chat(
            system=self.system_prompt,
            user=user_prompt,
            response_format="json",
        )
        return result.get("matches", [])
