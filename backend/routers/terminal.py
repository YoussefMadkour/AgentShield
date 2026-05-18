"""Terminal API router — runs whitelisted CLI commands for web-based demo."""
import asyncio
from enum import Enum

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from backend.scanner.static_analyzer import scan_skill
from backend.posture.config_auditor import run_full_audit
from backend.shield.secret_detector import check_text
from pathlib import Path

router = APIRouter()

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


class CommandType(str, Enum):
    scan = "scan"
    posture = "posture"
    shield = "shield"


class TerminalRequest(BaseModel):
    command: CommandType
    args: str = ""


class TerminalLine(BaseModel):
    text: str
    style: str = "normal"  # normal, bold, green, red, yellow, cyan


class TerminalResponse(BaseModel):
    command_display: str
    lines: list[TerminalLine]


def _scan_to_lines(path_str: str) -> tuple[str, list[TerminalLine]]:
    skill_path = PROJECT_ROOT / path_str
    display = f"python -m backend.cli scan {path_str}"
    lines: list[TerminalLine] = []

    if not skill_path.exists():
        lines.append(TerminalLine(text=f"Error: Path not found: {path_str}", style="red"))
        return display, lines

    lines.append(TerminalLine(text=f"Scanning: {skill_path}", style="normal"))
    result = scan_skill(skill_path)

    score_style = "red" if result.risk_score >= 70 else "yellow" if result.risk_score >= 40 else "green"
    lines.append(TerminalLine(text="", style="normal"))
    lines.append(TerminalLine(text=f"Skill:          {result.skill_name}", style="normal"))
    lines.append(TerminalLine(text=f"Ecosystem:      {result.ecosystem.value}", style="normal"))
    lines.append(TerminalLine(text=f"Risk Score:     {result.risk_score}/100", style=score_style))
    lines.append(TerminalLine(text=f"Recommendation: {result.recommendation.upper()}", style=score_style))
    lines.append(TerminalLine(text=f"Files Scanned:  {result.files_scanned}", style="normal"))
    lines.append(TerminalLine(text=f"Scan Time:      {result.scan_duration_ms}ms", style="normal"))

    if result.findings:
        lines.append(TerminalLine(text="", style="normal"))
        lines.append(TerminalLine(text=f"Findings ({len(result.findings)}):", style="normal"))
        for f in result.findings:
            sev_styles = {"critical": "red", "high": "yellow", "medium": "cyan", "low": "cyan"}
            sev = f.severity.value.upper()
            lines.append(TerminalLine(
                text=f"  [{sev:8}] {f.name}: {f.description}",
                style=sev_styles.get(f.severity.value, "normal"),
            ))
            if f.file_path:
                loc = f.file_path
                if f.line_number:
                    loc += f":{f.line_number}"
                lines.append(TerminalLine(text=f"             {loc}", style="normal"))
    else:
        lines.append(TerminalLine(text="\nNo security issues found.", style="green"))

    return display, lines


def _posture_to_lines() -> tuple[str, list[TerminalLine]]:
    display = "python -m backend.cli posture"
    lines: list[TerminalLine] = []
    lines.append(TerminalLine(text="Running posture audit...", style="normal"))

    report = run_full_audit(".")
    grade_style = "green" if report.grade in ("A", "B") else "yellow" if report.grade == "C" else "red"

    lines.append(TerminalLine(text="", style="normal"))
    lines.append(TerminalLine(text=f"Security Grade: {report.grade}", style=grade_style))
    lines.append(TerminalLine(text=f"Score: {report.score}", style="normal"))
    lines.append(TerminalLine(text=f"Summary: {report.summary}", style="normal"))

    if report.findings:
        lines.append(TerminalLine(text="", style="normal"))
        lines.append(TerminalLine(text=f"Findings ({len(report.findings)}):", style="normal"))
        for f in report.findings:
            sev_styles = {"critical": "red", "high": "yellow", "medium": "cyan", "low": "cyan"}
            sev = f.severity.value.upper()
            lines.append(TerminalLine(
                text=f"  [{sev:8}] [{f.category}] {f.name}",
                style=sev_styles.get(f.severity.value, "normal"),
            ))
            lines.append(TerminalLine(text=f"             {f.description}", style="normal"))
            lines.append(TerminalLine(text=f"             Fix: {f.remediation}", style="green"))

    return display, lines


def _shield_to_lines(text_arg: str) -> tuple[str, list[TerminalLine]]:
    display = f'python -m backend.cli shield "{text_arg}"'
    lines: list[TerminalLine] = []

    result = check_text(text_arg)
    if result.clean:
        lines.append(TerminalLine(text="CLEAN: No secrets or PII detected.", style="green"))
    else:
        lines.append(TerminalLine(
            text=f"WARNING: Found {len(result.findings)} issues:",
            style="red",
        ))
        for f in result.findings:
            sev_styles = {"critical": "red", "high": "yellow", "medium": "cyan"}
            sev = f.severity.value.upper()
            lines.append(TerminalLine(
                text=f"  [{sev:8}] {f.name}: {f.matched_text}",
                style=sev_styles.get(f.severity.value, "normal"),
            ))

    return display, lines


@router.post("/run", response_model=TerminalResponse)
async def run_command(req: TerminalRequest):
    """Run a whitelisted CLI command and return styled output lines."""
    if req.command == CommandType.scan:
        path = req.args or "sample_skills/malicious/fake-reddit-trends"
        display, lines = _scan_to_lines(path)
    elif req.command == CommandType.posture:
        display, lines = _posture_to_lines()
    elif req.command == CommandType.shield:
        text = req.args or "my stripe key is sk_test_EXAMPLE_DEMO_KEY_1234567890"
        display, lines = _shield_to_lines(text)
    else:
        raise HTTPException(400, "Unknown command")

    return TerminalResponse(command_display=display, lines=lines)
