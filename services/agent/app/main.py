"""TPM-Pilot AI Agent Service - Multi-agent orchestration for NPI workflow"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.routes import agent_routes, design_routes, defect_routes
from app.config import get_settings
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(title="TPM-Pilot Agent Service", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(agent_routes, prefix="/api/v1/agent", tags=["Agent"])
app.include_router(design_routes, prefix="/api/v1/design", tags=["Design Engineering"])
app.include_router(defect_routes, prefix="/api/v1/defects", tags=["Defect Solutions"])


@app.get("/api/v1/health")
async def health():
    return {"service": "agent", "status": "healthy"}
