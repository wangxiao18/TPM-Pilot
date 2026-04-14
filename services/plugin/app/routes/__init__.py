"""Plugin service API routes"""
from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import select

from app.dependencies import get_current_user, get_current_tenant, require_role
from app.models import PluginInstance, User, Tenant
from app.database import get_db

plugin_routes = APIRouter()


class InstallPluginRequest(BaseModel):
    plugin_id: str
    config: dict = {}


class UpdatePluginRequest(BaseModel):
    config: Optional[dict] = None
    is_enabled: Optional[bool] = None


@plugin_routes.get("/available")
async def list_available_plugins(request: Request):
    """List all available plugins"""
    loader = request.app.state.plugin_loader
    return loader.list_plugins()


@plugin_routes.get("/installed")
async def list_installed_plugins(
    db=Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: Tenant = Depends(get_current_tenant),
):
    """List installed plugins for current tenant"""
    result = await db.execute(
        select(PluginInstance).where(PluginInstance.tenant_id == tenant.id)
    )
    return result.scalars().all()


@plugin_routes.post("/install")
async def install_plugin(
    req: InstallPluginRequest,
    request: Request,
    db=Depends(get_db),
    user: User = Depends(require_role("admin")),
    tenant: Tenant = Depends(get_current_tenant),
):
    """Install a plugin for the tenant"""
    loader = request.app.state.plugin_loader
    plugin = loader.get_plugin(req.plugin_id)
    if not plugin:
        raise HTTPException(status_code=404, detail=f"Plugin '{req.plugin_id}' not found")

    manifest = plugin["manifest"]
    instance = PluginInstance(
        tenant_id=tenant.id,
        plugin_id=req.plugin_id,
        version=manifest.get("version", "1.0.0"),
        config=req.config,
    )
    db.add(instance)
    await db.commit()
    await db.refresh(instance)
    return {"id": instance.id, "plugin_id": req.plugin_id, "status": "installed"}


@plugin_routes.put("/{instance_id}")
async def update_plugin(
    instance_id: str,
    req: UpdatePluginRequest,
    db=Depends(get_db),
    user: User = Depends(require_role("admin")),
):
    result = await db.execute(select(PluginInstance).where(PluginInstance.id == instance_id))
    instance = result.scalar_one_or_none()
    if not instance:
        raise HTTPException(status_code=404, detail="Plugin instance not found")
    if req.config is not None:
        instance.config = req.config
    if req.is_enabled is not None:
        instance.is_enabled = req.is_enabled
    await db.commit()
    return {"updated": True}


@plugin_routes.delete("/{instance_id}")
async def uninstall_plugin(
    instance_id: str,
    db=Depends(get_db),
    user: User = Depends(require_role("admin")),
):
    result = await db.execute(select(PluginInstance).where(PluginInstance.id == instance_id))
    instance = result.scalar_one_or_none()
    if not instance:
        raise HTTPException(status_code=404, detail="Plugin instance not found")
    await db.delete(instance)
    await db.commit()
    return {"uninstalled": True}


@plugin_routes.post("/{instance_id}/test")
async def test_plugin(
    instance_id: str,
    request: Request,
    db=Depends(get_db),
    user: User = Depends(require_role("admin")),
):
    """Test a plugin connection"""
    result = await db.execute(select(PluginInstance).where(PluginInstance.id == instance_id))
    instance = result.scalar_one_or_none()
    if not instance:
        raise HTTPException(status_code=404, detail="Plugin instance not found")

    loader = request.app.state.plugin_loader
    plugin = loader.get_plugin(instance.plugin_id)
    if not plugin:
        raise HTTPException(status_code=404, detail="Plugin not found")

    plugin_class = plugin["class"]
    plugin_instance = plugin_class(config=instance.config, tenant_id=instance.tenant_id)
    healthy = await plugin_instance.health_check()
    return {"plugin_id": instance.plugin_id, "healthy": healthy}
