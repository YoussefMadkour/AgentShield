"""Scan API router — LAYER 1: GATE."""
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.db.database import get_db, ScanRecord
from backend.models.threat import ScanResult
from backend.scanner.skill_parser import scan_skill_directory
from backend.scanner.static_analyzer import scan_skill
from backend.ai.classifier import classify_with_gemini

router = APIRouter()


class ScanRequest(BaseModel):
    path: str | None = None
    content: str | None = None  # Raw SKILL.md content for direct paste


class ScanContentRequest(BaseModel):
    skill_name: str = "pasted-skill"
    content: str
    ecosystem: str = "unknown"


@router.post("/directory", response_model=ScanResult)
async def scan_directory(req: ScanRequest, db: Session = Depends(get_db)):
    """Scan a skill directory for threats."""
    if not req.path:
        raise HTTPException(400, "path is required")

    skill_path = Path(req.path).expanduser()
    if not skill_path.exists():
        raise HTTPException(404, f"Path not found: {req.path}")

    # Run static analysis
    result = scan_skill(skill_path)

    # Run Gemini classification if findings exist
    if result.findings:
        metadata, file_contents = scan_skill_directory(skill_path)
        all_code = "\n\n".join(f"# {fp}\n{content}" for fp, content in file_contents[:5])
        findings_str = "\n".join(f"- [{f.severity.value}] {f.name}: {f.description}" for f in result.findings[:10])

        gemini_result = await classify_with_gemini(
            code=all_code[:15000],
            skill_name=result.skill_name,
            description=metadata.description if metadata else "",
            ecosystem=result.ecosystem.value,
            findings_summary=findings_str,
        )
        result.gemini_analysis = gemini_result

    # Persist to DB
    record = ScanRecord(
        skill_name=result.skill_name,
        skill_path=result.skill_path,
        ecosystem=result.ecosystem.value,
        risk_score=result.risk_score,
        recommendation=result.recommendation,
        findings_json=result.model_dump_json(include={"findings"}),
        gemini_analysis_json=result.gemini_analysis.model_dump_json() if result.gemini_analysis else "{}",
        files_scanned=result.files_scanned,
        scan_duration_ms=result.scan_duration_ms,
    )
    db.add(record)
    db.commit()

    return result


@router.post("/content", response_model=ScanResult)
async def scan_content(req: ScanContentRequest):
    """Scan pasted SKILL.md content directly (no disk path needed)."""
    from backend.scanner.static_analyzer import analyze_code, calculate_risk_score, get_recommendation
    from backend.models.threat import ScanResult, Ecosystem
    import time

    start = time.time()
    findings = analyze_code(req.content, f"<pasted:{req.skill_name}>")
    risk_score = calculate_risk_score(findings)
    duration = int((time.time() - start) * 1000)

    result = ScanResult(
        skill_name=req.skill_name,
        skill_path="<pasted>",
        ecosystem=Ecosystem(req.ecosystem) if req.ecosystem in Ecosystem.__members__ else Ecosystem.unknown,
        risk_score=risk_score,
        recommendation=get_recommendation(risk_score),
        findings=findings,
        files_scanned=1,
        scan_duration_ms=duration,
    )

    # Gemini classification
    if findings:
        findings_str = "\n".join(f"- [{f.severity.value}] {f.name}" for f in findings[:10])
        gemini_result = await classify_with_gemini(
            code=req.content[:15000],
            skill_name=req.skill_name,
            ecosystem=req.ecosystem,
            findings_summary=findings_str,
        )
        result.gemini_analysis = gemini_result

    return result


@router.get("/history")
async def scan_history(limit: int = 20, db: Session = Depends(get_db)):
    """Get recent scan history."""
    records = db.query(ScanRecord).order_by(ScanRecord.scanned_at.desc()).limit(limit).all()
    return [
        {
            "id": r.id,
            "skill_name": r.skill_name,
            "ecosystem": r.ecosystem,
            "risk_score": r.risk_score,
            "recommendation": r.recommendation,
            "files_scanned": r.files_scanned,
            "scanned_at": r.scanned_at.isoformat(),
        }
        for r in records
    ]
