"""Pydantic models for threats, scan results, and posture reports."""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class Severity(str, Enum):
    critical = "critical"
    high = "high"
    medium = "medium"
    low = "low"
    info = "info"


class Ecosystem(str, Enum):
    openclaw = "openclaw"
    hermes = "hermes"
    claude_code = "claude_code"
    mcp = "mcp"
    unknown = "unknown"


class Finding(BaseModel):
    """A single security finding from scanning or auditing."""
    rule_id: str
    name: str
    severity: Severity
    description: str
    file_path: str | None = None
    line_number: int | None = None
    matched_text: str | None = None
    confidence: float = Field(ge=0, le=1, default=0.8)


class GeminiAnalysis(BaseModel):
    """Gemini AI threat classification result."""
    verdict: str  # "malicious", "suspicious", "benign"
    confidence: float = Field(ge=0, le=1)
    reasoning: str
    threats: list[str] = Field(default_factory=list)


class ScanResult(BaseModel):
    """Complete result from scanning a skill/plugin."""
    skill_name: str
    skill_path: str
    ecosystem: Ecosystem
    risk_score: int = Field(ge=0, le=100)
    recommendation: str  # "block", "warn", "allow"
    findings: list[Finding] = Field(default_factory=list)
    gemini_analysis: GeminiAnalysis | None = None
    files_scanned: int = 0
    scan_duration_ms: int = 0
    scanned_at: datetime = Field(default_factory=datetime.utcnow)


class PostureFinding(BaseModel):
    """A single finding from posture audit."""
    category: str  # "secrets", "permissions", "configuration", "mcp"
    name: str
    severity: Severity
    description: str
    file_path: str | None = None
    line_number: int | None = None
    remediation: str
    current_value: str | None = None


class PostureReport(BaseModel):
    """Complete posture audit report."""
    grade: str  # A-F
    score: int
    summary: str
    findings: list[PostureFinding] = Field(default_factory=list)
    ecosystems_checked: list[str] = Field(default_factory=list)
    scanned_at: datetime = Field(default_factory=datetime.utcnow)


class ShieldResult(BaseModel):
    """Result from output/egress scanning."""
    clean: bool
    findings: list[Finding] = Field(default_factory=list)
    text_length: int = 0
    scan_duration_ms: int = 0


class SkillMetadata(BaseModel):
    """Parsed metadata from a SKILL.md file."""
    name: str
    description: str = ""
    version: str = ""
    author: str = ""
    ecosystem: Ecosystem = Ecosystem.unknown
    permissions: list[str] = Field(default_factory=list)
    triggers: list[dict] = Field(default_factory=list)
    env_requirements: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    category: str = ""
    raw_frontmatter: dict = Field(default_factory=dict)
    body_content: str = ""
    file_path: str = ""
