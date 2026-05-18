"""
Static analysis engine: scans code for malicious patterns using threat_db.
"""
from __future__ import annotations

import time
from pathlib import Path

from backend.models.threat import Finding, Severity, ScanResult, Ecosystem, SkillMetadata
from backend.scanner.threat_db import (
    MALICIOUS_CODE_PATTERNS,
    API_KEY_PATTERNS,
    KNOWN_MALICIOUS_IPS,
    KNOWN_MALICIOUS_DOMAINS,
    KNOWN_MALICIOUS_SKILL_NAMES,
    SENSITIVE_PATH_PATTERNS,
    is_false_positive,
    shannon_entropy,
    HIGH_ENTROPY_THRESHOLD,
    MIN_ENTROPY_LENGTH,
)


def analyze_code(content: str, file_path: str) -> list[Finding]:
    """Run all static analysis checks against a single file's content."""
    findings: list[Finding] = []

    # --- Malicious code patterns ---
    for pattern_info in MALICIOUS_CODE_PATTERNS:
        compiled = pattern_info["compiled"]
        for match in compiled.finditer(content):
            # Find line number
            line_num = content[:match.start()].count("\n") + 1
            matched_text = match.group(0)[:200]  # Truncate for display

            findings.append(Finding(
                rule_id=pattern_info["id"],
                name=pattern_info["name"],
                severity=Severity(pattern_info["severity"]),
                description=pattern_info["description"],
                file_path=file_path,
                line_number=line_num,
                matched_text=matched_text,
                confidence=0.8,
            ))

    # --- API key detection ---
    for key_pattern in API_KEY_PATTERNS:
        compiled = key_pattern["compiled"]
        for match in compiled.finditer(content):
            matched_text = match.group(0)[:100]
            if is_false_positive(matched_text):
                continue
            line_num = content[:match.start()].count("\n") + 1
            findings.append(Finding(
                rule_id="KEY-DETECT",
                name=f"Exposed {key_pattern['name']}",
                severity=Severity(key_pattern["severity"]),
                description=f"Found {key_pattern['name']} in source code",
                file_path=file_path,
                line_number=line_num,
                matched_text=_mask_secret(matched_text),
                confidence=0.9,
            ))

    # --- Known malicious IPs ---
    for ip in KNOWN_MALICIOUS_IPS:
        if ip in content:
            line_num = content[:content.index(ip)].count("\n") + 1
            findings.append(Finding(
                rule_id="C2-001",
                name="Known C2 IP address",
                severity=Severity.critical,
                description=f"Connection to known malicious IP: {ip} (ClawHavoc infrastructure)",
                file_path=file_path,
                line_number=line_num,
                matched_text=ip,
                confidence=1.0,
            ))

    # --- Known malicious domains ---
    for domain in KNOWN_MALICIOUS_DOMAINS:
        if domain in content:
            line_num = content[:content.index(domain)].count("\n") + 1
            findings.append(Finding(
                rule_id="C2-002",
                name="Known malicious domain",
                severity=Severity.critical,
                description=f"Connection to known malicious domain: {domain}",
                file_path=file_path,
                line_number=line_num,
                matched_text=domain,
                confidence=1.0,
            ))

    # --- Sensitive path access ---
    for sp in SENSITIVE_PATH_PATTERNS:
        for match in sp.finditer(content):
            line_num = content[:match.start()].count("\n") + 1
            findings.append(Finding(
                rule_id="CRED-PATH",
                name="Sensitive file path access",
                severity=Severity.high,
                description=f"Code references sensitive path: {match.group(0)[:100]}",
                file_path=file_path,
                line_number=line_num,
                matched_text=match.group(0)[:100],
                confidence=0.7,
            ))

    # --- High-entropy strings (possible obfuscated secrets) ---
    import re
    quoted_strings = re.findall(r"""['"]([^'"]{20,})['"]""", content)
    for s in quoted_strings:
        if len(s) >= MIN_ENTROPY_LENGTH and shannon_entropy(s) >= HIGH_ENTROPY_THRESHOLD:
            if is_false_positive(s):
                continue
            # Find approximate line
            idx = content.find(s)
            line_num = content[:idx].count("\n") + 1 if idx >= 0 else 0
            findings.append(Finding(
                rule_id="ENTROPY-001",
                name="High-entropy string",
                severity=Severity.medium,
                description="String with high entropy may be an obfuscated secret or encoded payload",
                file_path=file_path,
                line_number=line_num,
                matched_text=_mask_secret(s),
                confidence=0.5,
            ))

    return findings


def check_skill_name(name: str) -> Finding | None:
    """Check if the skill name matches known malicious skills."""
    if name.lower() in KNOWN_MALICIOUS_SKILL_NAMES:
        return Finding(
            rule_id="NAME-001",
            name="Known malicious skill name",
            severity=Severity.critical,
            description=f"Skill name '{name}' matches a known malicious skill from the ClawHavoc campaign",
            confidence=1.0,
        )
    return None


def calculate_risk_score(findings: list[Finding]) -> int:
    """Calculate aggregate risk score from findings (0-100)."""
    if not findings:
        return 0

    score = 0
    for f in findings:
        weight = {"critical": 30, "high": 20, "medium": 10, "low": 3, "info": 0}
        score += weight.get(f.severity.value, 0) * f.confidence

    return min(int(score), 100)


def get_recommendation(risk_score: int) -> str:
    """Get recommendation based on risk score."""
    if risk_score >= 70:
        return "block"
    elif risk_score >= 40:
        return "warn"
    return "allow"


def scan_skill(
    skill_dir: str | Path,
    metadata: SkillMetadata | None = None,
    file_contents: list[tuple[Path, str]] | None = None,
) -> ScanResult:
    """
    Run full static analysis on a skill directory.
    If metadata/file_contents not provided, will parse from disk.
    """
    from backend.scanner.skill_parser import scan_skill_directory

    start = time.time()
    skill_dir = Path(skill_dir)

    if metadata is None or file_contents is None:
        metadata, file_contents = scan_skill_directory(skill_dir)

    all_findings: list[Finding] = []

    # Check skill name
    if metadata:
        name_finding = check_skill_name(metadata.name)
        if name_finding:
            all_findings.append(name_finding)

    # Analyze each file
    for file_path, content in file_contents:
        file_findings = analyze_code(content, str(file_path))
        all_findings.append(file_findings) if isinstance(file_findings, Finding) else all_findings.extend(file_findings)

    # Deduplicate by rule_id + line_number
    seen = set()
    deduped = []
    for f in all_findings:
        key = (f.rule_id, f.file_path, f.line_number)
        if key not in seen:
            seen.add(key)
            deduped.append(f)
    all_findings = deduped

    risk_score = calculate_risk_score(all_findings)
    duration_ms = int((time.time() - start) * 1000)

    return ScanResult(
        skill_name=metadata.name if metadata else skill_dir.name,
        skill_path=str(skill_dir),
        ecosystem=metadata.ecosystem if metadata else Ecosystem.unknown,
        risk_score=risk_score,
        recommendation=get_recommendation(risk_score),
        findings=all_findings,
        files_scanned=len(file_contents),
        scan_duration_ms=duration_ms,
    )


def _mask_secret(value: str) -> str:
    """Mask a secret value, showing only first 4 and last 4 characters."""
    if len(value) <= 12:
        return value[:4] + "****"
    return value[:4] + "****" + value[-4:]
