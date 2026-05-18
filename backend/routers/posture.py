"""Posture API router — LAYER 2: POSTURE."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.db.database import get_db, PostureRecord
from backend.models.threat import PostureReport
from backend.posture.config_auditor import run_full_audit

router = APIRouter()


class PostureRequest(BaseModel):
    workspace_path: str = "."
    scan_home: bool = True


@router.post("/audit", response_model=PostureReport)
async def audit_posture(req: PostureRequest = PostureRequest(), db: Session = Depends(get_db)):
    """Run a full security posture audit."""
    report = run_full_audit(req.workspace_path)

    # Persist to DB
    record = PostureRecord(
        grade=report.grade,
        score=report.score,
        summary=report.summary,
        findings_json=report.model_dump_json(include={"findings"}),
        ecosystems_checked=str(report.ecosystems_checked),
    )
    db.add(record)
    db.commit()

    return report


@router.get("/latest", response_model=PostureReport | None)
async def get_latest_posture(db: Session = Depends(get_db)):
    """Get the most recent posture audit result."""
    record = db.query(PostureRecord).order_by(PostureRecord.scanned_at.desc()).first()
    if not record:
        return None

    import json
    findings_data = json.loads(record.findings_json) if record.findings_json else {"findings": []}

    return PostureReport(
        grade=record.grade,
        score=record.score,
        summary=record.summary,
        findings=findings_data.get("findings", []),
        ecosystems_checked=json.loads(record.ecosystems_checked) if record.ecosystems_checked else [],
        scanned_at=record.scanned_at,
    )


@router.get("/history")
async def posture_history(limit: int = 10, db: Session = Depends(get_db)):
    """Get posture audit history."""
    records = db.query(PostureRecord).order_by(PostureRecord.scanned_at.desc()).limit(limit).all()
    return [
        {
            "id": r.id,
            "grade": r.grade,
            "score": r.score,
            "summary": r.summary,
            "scanned_at": r.scanned_at.isoformat(),
        }
        for r in records
    ]
