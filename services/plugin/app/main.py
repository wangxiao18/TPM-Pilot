"""TPM-Pilot Plugin Service - Extensible integration framework"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.routes import plugin_routes
from app.config import get_settings
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load plugins on startup
    from app.loader import PluginLoader
    app.state.plugin_loader = PluginLoader(settings.plugin_dir)
    app.state.plugin_loader.load_all()
    yield


app = FastAPI(title="TPM-Pilot Plugin Service", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(plugin_routes, prefix="/api/v1/plugins", tags=["Plugins"])


@app.get("/api/v1/health")
async def health():
    return {"service": "plugin", "status": "healthy"}
