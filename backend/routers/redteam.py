"""Red Team API router — adversarial testing of AgentShield's detection layers."""
from fastapi import APIRouter
from pydantic import BaseModel

from backend.redteam.attacks import ATTACKS, ATTACK_CATEGORIES, get_attack
from backend.scanner.static_analyzer import analyze_code, calculate_risk_score
from backend.shield.secret_detector import check_text

router = APIRouter()


class AttackResult(BaseModel):
    attack_id: str
    attack_name: str
    category: str
    severity: str
    detected: bool
    risk_score: int
    findings_count: int
    findings: list[dict]
    expected_detections: list[str]
    actual_detections: list[str]
    detection_rate: float  # 0-1, how many expected rules fired


@router.get("/attacks")
async def list_attacks():
    """List all available adversarial attacks."""
    return {
        "categories": ATTACK_CATEGORIES,
        "attacks": [
            {
                "id": a["id"],
                "category": a["category"],
                "name": a["name"],
                "severity": a["severity"],
                "description": a["description"],
                "test_layer": a.get("test_layer", "gate"),
            }
            for a in ATTACKS
        ],
        "total": len(ATTACKS),
    }


@router.post("/run/{attack_id}", response_model=AttackResult)
async def run_attack(attack_id: str):
    """Run a specific adversarial attack and see if AgentShield catches it."""
    attack = get_attack(attack_id)
    if not attack:
        from fastapi import HTTPException
        raise HTTPException(404, f"Attack '{attack_id}' not found")

    payload = attack["payload"]
    test_layer = attack.get("test_layer", "gate")
    expected = attack["expected_detections"]

    # Run through the appropriate detection layer
    if test_layer == "shield":
        result = check_text(payload)
        findings = [
            {
                "rule_id": f.rule_id,
                "name": f.name,
                "severity": f.severity.value,
                "description": f.description,
                "matched_text": f.matched_text,
            }
            for f in result.findings
        ]
        actual_rules = [f.rule_id for f in result.findings]
        risk_score = 0 if result.clean else min(len(result.findings) * 30, 100)
    else:
        code_findings = analyze_code(payload, f"<redteam:{attack_id}>")
        findings = [
            {
                "rule_id": f.rule_id,
                "name": f.name,
                "severity": f.severity.value,
                "description": f.description,
                "matched_text": f.matched_text,
            }
            for f in code_findings
        ]
        actual_rules = [f.rule_id for f in code_findings]
        risk_score = calculate_risk_score(code_findings)

    # Calculate detection rate
    matched_expected = sum(1 for e in expected if e in actual_rules)
    detection_rate = matched_expected / len(expected) if expected else 1.0

    return AttackResult(
        attack_id=attack_id,
        attack_name=attack["name"],
        category=attack["category"],
        severity=attack["severity"],
        detected=len(findings) > 0,
        risk_score=risk_score,
        findings_count=len(findings),
        findings=findings,
        expected_detections=expected,
        actual_detections=actual_rules,
        detection_rate=detection_rate,
    )


@router.post("/run-all")
async def run_all_attacks():
    """Run ALL adversarial attacks and return a summary."""
    results = []
    for attack in ATTACKS:
        payload = attack["payload"]
        test_layer = attack.get("test_layer", "gate")
        expected = attack["expected_detections"]

        if test_layer == "shield":
            result = check_text(payload)
            detected = not result.clean
            findings_count = len(result.findings)
            actual_rules = [f.rule_id for f in result.findings]
        else:
            code_findings = analyze_code(payload, f"<redteam:{attack['id']}>")
            detected = len(code_findings) > 0
            findings_count = len(code_findings)
            actual_rules = [f.rule_id for f in code_findings]

        matched = sum(1 for e in expected if e in actual_rules)
        rate = matched / len(expected) if expected else 1.0

        results.append({
            "attack_id": attack["id"],
            "name": attack["name"],
            "category": attack["category"],
            "severity": attack["severity"],
            "detected": detected,
            "findings_count": findings_count,
            "detection_rate": rate,
        })

    total = len(results)
    caught = sum(1 for r in results if r["detected"])

    return {
        "total_attacks": total,
        "caught": caught,
        "missed": total - caught,
        "overall_detection_rate": caught / total if total else 0,
        "results": results,
    }
