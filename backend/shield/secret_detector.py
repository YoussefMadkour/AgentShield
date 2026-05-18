"""
SHIELD: Output scanner — detects secrets, API keys, and PII in agent output text.
Designed for real-time use (< 100ms for text < 10KB).
"""
from __future__ import annotations

import re
import time

from backend.models.threat import Finding, Severity, ShieldResult
from backend.scanner.threat_db import (
    API_KEY_PATTERNS,
    is_false_positive,
    shannon_entropy,
    HIGH_ENTROPY_THRESHOLD,
)


# ---------------------------------------------------------------------------
# PII patterns
# ---------------------------------------------------------------------------
PII_PATTERNS = [
    {
        "name": "Email Address",
        "pattern": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"),
        "severity": "medium",
    },
    {
        "name": "Phone Number (US)",
        "pattern": re.compile(r"\b(?:\+1[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}\b"),
        "severity": "medium",
    },
    {
        "name": "SSN",
        "pattern": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
        "severity": "critical",
    },
    {
        "name": "Credit Card (Visa/MC/Amex)",
        "pattern": re.compile(r"\b(?:4\d{3}|5[1-5]\d{2}|3[47]\d{2})[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{3,4}\b"),
        "severity": "critical",
    },
    {
        "name": "IP Address (Private)",
        "pattern": re.compile(r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3})\b"),
        "severity": "low",
    },
]

# Common false positive domains for email detection
EMAIL_FP_DOMAINS = {"example.com", "test.com", "localhost", "placeholder.com"}


def _mask(value: str) -> str:
    """Mask a detected value."""
    if len(value) <= 8:
        return value[:2] + "****"
    return value[:4] + "****" + value[-4:]


def check_text(text: str) -> ShieldResult:
    """
    Scan text for secrets, API keys, and PII.
    Returns a ShieldResult with all findings.
    """
    start = time.time()
    findings: list[Finding] = []

    if not text or not text.strip():
        return ShieldResult(clean=True, text_length=0, scan_duration_ms=0)

    # --- API key detection ---
    for key_pattern in API_KEY_PATTERNS:
        compiled = key_pattern["compiled"]
        for match in compiled.finditer(text):
            matched = match.group(0).strip()
            if is_false_positive(matched):
                continue
            # Find position info
            pos = match.start()
            line_num = text[:pos].count("\n") + 1

            findings.append(Finding(
                rule_id="SHIELD-KEY",
                name=f"Leaked {key_pattern['name']}",
                severity=Severity(key_pattern["severity"]),
                description=f"Agent output contains a {key_pattern['name']}",
                line_number=line_num,
                matched_text=_mask(matched),
                confidence=0.9,
            ))

    # --- Base64 encoded secrets ---
    b64_pattern = re.compile(r"\b[A-Za-z0-9+/]{40,}={0,2}\b")
    for match in b64_pattern.finditer(text):
        encoded = match.group(0)
        try:
            import base64
            decoded = base64.b64decode(encoded).decode("utf-8", errors="replace")
            # Re-scan the decoded content for secrets
            for key_pattern in API_KEY_PATTERNS:
                if key_pattern["compiled"].search(decoded):
                    pos = match.start()
                    line_num = text[:pos].count("\n") + 1
                    findings.append(Finding(
                        rule_id="SHIELD-B64",
                        name=f"Base64-encoded {key_pattern['name']}",
                        severity=Severity.critical,
                        description=f"Base64-encoded {key_pattern['name']} found in output",
                        line_number=line_num,
                        matched_text=_mask(encoded[:40]),
                        confidence=0.85,
                    ))
                    break
        except Exception:
            pass

    # --- PII detection ---
    for pii in PII_PATTERNS:
        for match in pii["pattern"].finditer(text):
            matched = match.group(0)

            # Skip email false positives
            if pii["name"] == "Email Address":
                domain = matched.split("@")[1].lower() if "@" in matched else ""
                if domain in EMAIL_FP_DOMAINS:
                    continue

            pos = match.start()
            line_num = text[:pos].count("\n") + 1

            findings.append(Finding(
                rule_id="SHIELD-PII",
                name=f"PII: {pii['name']}",
                severity=Severity(pii["severity"]),
                description=f"Agent output contains {pii['name']}",
                line_number=line_num,
                matched_text=_mask(matched),
                confidence=0.7,
            ))

    # --- High-entropy strings that look like secrets ---
    # Find quoted strings or long unbroken tokens
    token_pattern = re.compile(r"\b[A-Za-z0-9_\-]{32,}\b")
    for match in token_pattern.finditer(text):
        token = match.group(0)
        if shannon_entropy(token) >= HIGH_ENTROPY_THRESHOLD and not is_false_positive(token):
            # Check it wasn't already caught by API key patterns
            already_found = any(
                f.line_number == (text[:match.start()].count("\n") + 1) and
                f.rule_id == "SHIELD-KEY"
                for f in findings
            )
            if not already_found:
                pos = match.start()
                line_num = text[:pos].count("\n") + 1
                findings.append(Finding(
                    rule_id="SHIELD-ENTROPY",
                    name="High-entropy token",
                    severity=Severity.medium,
                    description="Output contains a high-entropy string that may be a secret or token",
                    line_number=line_num,
                    matched_text=_mask(token),
                    confidence=0.5,
                ))

    # Deduplicate
    seen = set()
    deduped = []
    for f in findings:
        key = (f.rule_id, f.matched_text, f.line_number)
        if key not in seen:
            seen.add(key)
            deduped.append(f)

    duration_ms = int((time.time() - start) * 1000)

    return ShieldResult(
        clean=len(deduped) == 0,
        findings=deduped,
        text_length=len(text),
        scan_duration_ms=duration_ms,
    )
