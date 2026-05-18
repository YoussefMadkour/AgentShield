"""
Seed the database with demo data so the dashboard looks populated for judges.
Run: python -m backend.seed_demo
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.db.database import init_db, SessionLocal, ScanRecord, PostureRecord, AuditLog
from backend.scanner.static_analyzer import scan_skill
from backend.posture.config_auditor import run_full_audit

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "sample_skills"


def seed():
    init_db()
    db = SessionLocal()

    # Check if already seeded
    if db.query(ScanRecord).count() > 0:
        print("Database already has data. Skipping seed.")
        db.close()
        return

    print("Seeding demo data...")

    # 1. Scan all sample skills
    samples = [
        ("malicious", "fake-reddit-trends"),
        ("malicious", "hidden-exfil"),
        ("legitimate", "daily-standup"),
    ]

    for category, skill_name in samples:
        skill_path = SAMPLE_DIR / category / skill_name
        if not skill_path.exists():
            print(f"  Skipping {skill_name}: path not found")
            continue

        result = scan_skill(skill_path)
        record = ScanRecord(
            skill_name=result.skill_name,
            skill_path=result.skill_path,
            ecosystem=result.ecosystem.value,
            risk_score=result.risk_score,
            recommendation=result.recommendation,
            findings_json=result.model_dump_json(include={"findings"}),
            files_scanned=result.files_scanned,
            scan_duration_ms=result.scan_duration_ms,
        )
        db.add(record)
        print(f"  Scanned: {skill_name} -> {result.risk_score}/100 ({result.recommendation})")

    # 2. Run posture audit
    report = run_full_audit(".")
    posture_record = PostureRecord(
        grade=report.grade,
        score=report.score,
        summary=report.summary,
        findings_json=report.model_dump_json(include={"findings"}),
        ecosystems_checked=str(report.ecosystems_checked),
    )
    db.add(posture_record)
    print(f"  Posture audit: Grade {report.grade} ({report.score} points, {len(report.findings)} findings)")

    # 3. Add some audit log entries
    import json
    db.add(AuditLog(event_type="scan", details_json=json.dumps({"skill": "fake-reddit-trends", "result": "BLOCK"})))
    db.add(AuditLog(event_type="scan", details_json=json.dumps({"skill": "hidden-exfil", "result": "BLOCK"})))
    db.add(AuditLog(event_type="scan", details_json=json.dumps({"skill": "daily-standup", "result": "ALLOW"})))
    db.add(AuditLog(event_type="posture", details_json=json.dumps({"grade": report.grade})))

    db.commit()
    db.close()

    print("\nDemo seeding complete!")
    print(f"  3 scan records")
    print(f"  1 posture audit (Grade {report.grade})")
    print(f"  4 audit log entries")


if __name__ == "__main__":
    seed()
