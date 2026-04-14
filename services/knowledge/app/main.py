"""TPM-Pilot Knowledge Base Service - RAG document management"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.routes import kb_routes, document_routes, search_routes
from app.config import get_settings
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(title="TPM-Pilot Knowledge Service", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(kb_routes, prefix="/api/v1/knowledge-bases", tags=["Knowledge Bases"])
app.include_router(document_routes, prefix="/api/v1/documents", tags=["Documents"])
app.include_router(search_routes, prefix="/api/v1/search", tags=["Search"])


@app.get("/api/v1/health")
async def health():
    return {"service": "knowledge", "status": "healthy"}
