"""Dashboard API router — aggregated stats."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.db.database import get_db, ScanRecord, PostureRecord

router = APIRouter()


@router.get("/stats")
async def get_stats(db: Session = Depends(get_db)):
    """Get aggregated dashboard statistics."""
    total_scans = db.query(func.count(ScanRecord.id)).scalar() or 0
    threats_found = db.query(func.count(ScanRecord.id)).filter(ScanRecord.risk_score >= 40).scalar() or 0
    avg_risk = db.query(func.avg(ScanRecord.risk_score)).scalar() or 0

    # Latest posture
    latest_posture = db.query(PostureRecord).order_by(PostureRecord.scanned_at.desc()).first()

    # Recent scans
    recent = db.query(ScanRecord).order_by(ScanRecord.scanned_at.desc()).limit(10).all()

    return {
        "total_scans": total_scans,
        "threats_found": threats_found,
        "average_risk_score": round(avg_risk, 1),
        "posture_grade": latest_posture.grade if latest_posture else "N/A",
        "posture_score": latest_posture.score if latest_posture else 0,
        "recent_scans": [
            {
                "id": r.id,
                "skill_name": r.skill_name,
                "ecosystem": r.ecosystem,
                "risk_score": r.risk_score,
                "recommendation": r.recommendation,
                "scanned_at": r.scanned_at.isoformat(),
            }
            for r in recent
        ],
    }
