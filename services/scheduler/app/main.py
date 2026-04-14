"""TPM-Pilot Scheduler Service - Gantt chart generation and backward scheduling"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.routes import schedule_routes, export_routes, calendar_routes
from app.config import get_settings
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(title="TPM-Pilot Scheduler Service", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(schedule_routes, prefix="/api/v1/schedules", tags=["Schedules"])
app.include_router(export_routes, prefix="/api/v1/export", tags=["Export"])
app.include_router(calendar_routes, prefix="/api/v1/calendar", tags=["Calendar"])


@app.get("/api/v1/health")
async def health():
    return {"service": "scheduler", "status": "healthy"}
