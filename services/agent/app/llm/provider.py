"""LLM provider abstraction layer - supports multiple LLM backends"""
from abc import ABC, abstractmethod
from typing import Optional
import httpx
import json

from app.config import get_settings
settings = get_settings()


class LLMProvider(ABC):
    """Base class for all LLM providers"""

    @abstractmethod
    async def chat(
        self,
        system: str,
        user: str,
        response_format: Optional[str] = None,
        temperature: Optional[float] = None,
    ) -> dict | str:
        """Send a chat completion request"""
        pass

    @abstractmethod
    async def chat_stream(self, system: str, user: str):
        """Stream a chat completion response"""
        pass


class OpenAICompatibleProvider(LLMProvider):
    """OpenAI-compatible API provider (works with Qwen, DeepSeek, local models)"""

    def __init__(self):
        self.api_key = settings.llm_api_key
        self.base_url = settings.llm_api_base
        self.model = settings.llm_model
        self.max_tokens = settings.llm_max_tokens
        self.default_temperature = settings.llm_temperature

    async def chat(
        self,
        system: str,
        user: str,
        response_format: Optional[str] = None,
        temperature: Optional[float] = None,
    ) -> dict | str:
        # Fallback when no valid API key configured
        if not self.api_key or self.api_key == "your-api-key-here":
            return self._demo_response(response_format)

        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]

        payload: dict = {
            "model": self.model,
            "messages": messages,
            "max_tokens": self.max_tokens,
            "temperature": temperature or self.default_temperature,
        }
        if response_format == "json":
            payload["response_format"] = {"type": "json_object"}

        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                resp = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json=payload,
                )
                resp.raise_for_status()
                data = resp.json()

            content = data["choices"][0]["message"]["content"]

            if response_format == "json":
                return json.loads(content)
            return content
        except Exception as e:
            # Graceful fallback when LLM is unavailable
            import logging
            logging.getLogger(__name__).warning(f"LLM call failed: {e}, using demo response")
            return self._demo_response(response_format)

    @staticmethod
    def _demo_response(response_format: Optional[str] = None) -> dict | str:
        """Return demo data when LLM is not available"""
        if response_format == "json":
            return {
                "tasks": [
                    {"id": "T01", "name": "项目立项与团队组建", "phase": "PD0", "duration_days": 10, "dependencies": [], "assignees": ["@TPM"], "resource": "会议室", "notes": "明确项目范围和资源"},
                    {"id": "T02", "name": "产品规格定义", "phase": "PD0", "duration_days": 15, "dependencies": ["T01"], "assignees": ["@PM", "@TPM"], "resource": "", "notes": "完成PRD"},
                    {"id": "T03", "name": "ID设计与评审", "phase": "PD1", "duration_days": 20, "dependencies": ["T02"], "assignees": ["@ID"], "resource": "", "notes": "外观设计方案"},
                    {"id": "T04", "name": "MD结构设计", "phase": "PD1", "duration_days": 30, "dependencies": ["T03"], "assignees": ["@MD"], "resource": "", "notes": "详细结构设计"},
                    {"id": "T05", "name": "EE硬件设计", "phase": "PD1", "duration_days": 25, "dependencies": ["T02"], "assignees": ["@EE"], "resource": "", "notes": "原理图设计"},
                    {"id": "T06", "name": "DFM评审", "phase": "PD2", "duration_days": 10, "dependencies": ["T04", "T05"], "assignees": ["@TPM", "@MD", "@EE"], "resource": "", "notes": "可制造性评审"},
                    {"id": "T07", "name": "EVT试产", "phase": "PD3", "duration_days": 30, "dependencies": ["T06"], "assignees": ["@TPM", "@Factory"], "resource": "产线", "notes": "工程验证试产"},
                    {"id": "T08", "name": "DVT测试验证", "phase": "PD4", "duration_days": 45, "dependencies": ["T07"], "assignees": ["@QA", "@TPM"], "resource": "实验室", "notes": "设计验证测试"},
                    {"id": "T09", "name": "PVT试产", "phase": "PD5", "duration_days": 30, "dependencies": ["T08"], "assignees": ["@TPM", "@Factory"], "resource": "产线", "notes": "小批量试产"},
                    {"id": "T10", "name": "MP量产爬坡", "phase": "PD6", "duration_days": 60, "dependencies": ["T09"], "assignees": ["@TPM", "@Factory"], "resource": "产线", "notes": "量产并爬坡"},
                ],
                "standard_lt_weeks": 78,
                "key_risks": ["供应链物料交期", "散热设计验证", "EMC测试风险"],
                "key_milestones": ["PRD冻结", "T0 Tooling", "EVT完成", "DVT通过", "MP开始"],
            }
        return "[Demo] LLM未配置有效API Key，当前返回演示数据。请在.env中配置LLM_API_KEY。"

    async def chat_stream(self, system: str, user: str):
        """Stream response - yields content chunks"""
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]

        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream(
                "POST",
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.model,
                    "messages": messages,
                    "max_tokens": self.max_tokens,
                    "stream": True,
                },
            ) as resp:
                async for line in resp.aiter_lines():
                    if line.startswith("data: ") and line != "data: [DONE]":
                        chunk = json.loads(line[6:])
                        delta = chunk.get("choices", [{}])[0].get("delta", {})
                        if "content" in delta:
                            yield delta["content"]


def get_llm_provider() -> LLMProvider:
    """Factory function to get the configured LLM provider"""
    return OpenAICompatibleProvider()
