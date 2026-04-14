"""Plugin loader - discovers and loads plugins from the plugins directory"""
import importlib.util
import sys
import yaml
from pathlib import Path
from typing import Any


class PluginLoader:
    """Discovers and loads plugins from the plugins directory"""

    def __init__(self, plugins_dir: str = "plugins"):
        self.plugins_dir = Path(plugins_dir)
        self.plugins: dict[str, Any] = {}

    def load_all(self):
        """Load all plugins from the plugins directory"""
        if not self.plugins_dir.exists():
            return

        for plugin_dir in self.plugins_dir.iterdir():
            if plugin_dir.is_dir() and not plugin_dir.name.startswith("_"):
                manifest = self._load_manifest(plugin_dir)
                if manifest:
                    self._load_plugin(plugin_dir, manifest)

    def _load_manifest(self, plugin_dir: Path) -> dict | None:
        manifest_file = plugin_dir / "manifest.yaml"
        if not manifest_file.exists():
            return None
        with open(manifest_file) as f:
            return yaml.safe_load(f)

    def _load_plugin(self, plugin_dir: Path, manifest: dict):
        plugin_id = manifest.get("plugin_id", plugin_dir.name)
        connector_file = plugin_dir / "connector.py"
        if connector_file.exists():
            # Ensure /app is on sys.path so plugins can import from app.*
            if "/app" not in sys.path:
                sys.path.insert(0, "/app")
            spec = importlib.util.spec_from_file_location(
                f"plugin_{plugin_id}", connector_file
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            # Look for a class that inherits from BasePlugin
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if isinstance(attr, type) and hasattr(attr, "get_manifest"):
                    self.plugins[plugin_id] = {
                        "manifest": manifest,
                        "class": attr,
                        "module": module,
                    }
                    break

    def get_plugin(self, plugin_id: str) -> Any | None:
        return self.plugins.get(plugin_id)

    def list_plugins(self) -> list[dict]:
        return [
            p["manifest"] for p in self.plugins.values()
        ]
