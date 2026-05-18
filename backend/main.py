"""AgentShield FastAPI application."""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.db.database import init_db
from backend.routers import scan, posture, shield, vault, redteam, dashboard, terminal, lobstertrap


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database on startup."""
    init_db()
    yield


app = FastAPI(
    title="AgentShield",
    description="The Guardian Agent that watches the watchers. AI agent security platform.",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS — allow localhost dev + production Vercel URLs
_origins = [
    "http://localhost:3000",
    "http://localhost:3001",
]
_extra = os.environ.get("CORS_ORIGINS", "")
if _extra:
    _origins.extend(o.strip() for o in _extra.split(",") if o.strip())

app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(scan.router, prefix="/api/scan", tags=["scan"])
app.include_router(posture.router, prefix="/api/posture", tags=["posture"])
app.include_router(shield.router, prefix="/api/shield", tags=["shield"])
app.include_router(vault.router, prefix="/api/vault", tags=["vault"])
app.include_router(redteam.router, prefix="/api/redteam", tags=["redteam"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])
app.include_router(terminal.router, prefix="/api/terminal", tags=["terminal"])
app.include_router(lobstertrap.router, prefix="/api/lobstertrap", tags=["lobstertrap"])


@app.get("/health")
async def health():
    return {"status": "ok", "service": "agentshield"}
