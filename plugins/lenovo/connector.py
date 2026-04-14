"""Lenovo MES System Connector Plugin"""
import httpx

from app.base_plugin import BasePlugin, PluginManifest


class LenovoMESPlugin(BasePlugin):
    """Connector for Lenovo factory MES system"""

    def get_manifest(self) -> PluginManifest:
        return PluginManifest(
            plugin_id="lenovo-mes",
            name="联想MES系统对接",
            version="1.0.0",
            description="对接联想工厂MES系统，拉取生产计划、设备状态和工单进度",
            author="TPM-Pilot Team",
            factory_types=["laptop_assembly"],
        )

    async def connect(self) -> bool:
        self.client = httpx.AsyncClient(
            base_url=self.config.get("mes_api_url", ""),
            headers={"Authorization": f"Bearer {self.config.get('mes_api_key', '')}"},
            timeout=30.0,
        )
        try:
            resp = await self.client.get("/api/health")
            return resp.status_code == 200
        except Exception:
            return False

    async def disconnect(self):
        if hasattr(self, "client"):
            await self.client.aclose()

    async def health_check(self) -> bool:
        return await self.connect()

    async def fetch_production_orders(self, params: dict = None) -> list[dict]:
        resp = await self.client.get(
            "/api/v1/production-orders",
            params={
                "factory": self.config.get("factory_code", ""),
                **(params or {}),
            },
        )
        resp.raise_for_status()
        return resp.json().get("data", [])

    async def fetch_equipment_status(self) -> list[dict]:
        resp = await self.client.get(
            "/api/v1/equipment/status",
            params={"factory": self.config.get("factory_code", "")},
        )
        resp.raise_for_status()
        return resp.json().get("data", [])

    async def fetch_work_order_progress(self, order_id: str) -> dict:
        resp = await self.client.get(f"/api/v1/work-orders/{order_id}/progress")
        resp.raise_for_status()
        return resp.json().get("data", {})
