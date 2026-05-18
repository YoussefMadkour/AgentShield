"""Shield API router — LAYER 4: SHIELD output scanner."""
from fastapi import APIRouter
from pydantic import BaseModel

from backend.models.threat import ShieldResult
from backend.shield.secret_detector import check_text

router = APIRouter()


class ShieldCheckRequest(BaseModel):
    text: str
    sensitivity: str = "balanced"  # "strict" | "balanced" | "permissive"


@router.post("/check", response_model=ShieldResult)
async def check_output(req: ShieldCheckRequest):
    """Scan text output for leaked secrets, API keys, and PII."""
    return check_text(req.text)
