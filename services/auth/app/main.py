"""TPM-Pilot Authentication Service"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.database import engine, Base
from app.routes import auth_routes, tenant_routes, user_routes
from app.config import get_settings
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Shutdown
    await engine.dispose()


app = FastAPI(
    title="TPM-Pilot Auth Service",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(tenant_routes, prefix="/api/v1/tenants", tags=["Tenants"])
app.include_router(user_routes, prefix="/api/v1/users", tags=["Users"])


@app.get("/api/v1/health")
async def health():
    return {"service": "auth", "status": "healthy"}
