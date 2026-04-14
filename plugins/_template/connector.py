"""Plugin Development Template - Copy and customize"""
import sys
sys.path.insert(0, "/app")

from services.plugin.app.base_plugin import BasePlugin, PluginManifest
import httpx


class TemplatePlugin(BasePlugin):
    """Template plugin - customize this for your factory system"""

    def get_manifest(self) -> PluginManifest:
        return PluginManifest(
            plugin_id="your-plugin-id",
            name="插件显示名称",
            version="1.0.0",
            description="插件功能描述",
            author="Your Name",
            factory_types=["laptop_assembly"],
        )

    async def connect(self) -> bool:
        """Establish connection to external system"""
        self.client = httpx.AsyncClient(
            base_url=self.config.get("api_url", ""),
            headers={"Authorization": f"Bearer {self.config.get('api_key', '')}"},
            timeout=30.0,
        )
        return True

    async def disconnect(self):
        if hasattr(self, "client"):
            await self.client.aclose()

    async def health_check(self) -> bool:
        try:
            resp = await self.client.get("/api/health")
            return resp.status_code == 200
        except Exception:
            return False
