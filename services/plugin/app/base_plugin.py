"""Base plugin interface"""
from abc import ABC, abstractmethod
from pydantic import BaseModel
from typing import Any


class PluginManifest(BaseModel):
    plugin_id: str
    name: str
    version: str
    description: str
    author: str = ""
    factory_types: list[str] = []
    config_schema: dict = {}
    provides: list[str] = []


class BasePlugin(ABC):
    """All plugins must inherit from this class"""

    def __init__(self, config: dict, tenant_id: str):
        self.config = config
        self.tenant_id = tenant_id

    @abstractmethod
    def get_manifest(self) -> PluginManifest:
        pass

    async def connect(self) -> bool:
        return True

    async def disconnect(self):
        pass

    async def health_check(self) -> bool:
        return True
