"""
AgentShield MCP Server — exposes security tools to MCP-compatible AI agents.

Usage:
  python -m backend.mcp_server

Add to Claude Code / Cursor / VS Code:
  {
    "mcpServers": {
      "agentshield": {
        "command": "python",
        "args": ["-m", "backend.mcp_server"],
        "env": { "GEMINI_API_KEY": "..." }
      }
    }
  }
"""
import asyncio
import json
import sys
from pathlib import Path

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Ensure project root is in path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.db.database import init_db
from backend.scanner.skill_parser import scan_skill_directory
from backend.scanner.static_analyzer import scan_skill
from backend.posture.config_auditor import run_full_audit
from backend.shield.secret_detector import check_text

server = Server("agentshield")

# ---------------------------------------------------------------------------
# Tool definitions
# ---------------------------------------------------------------------------

TOOLS = [
    Tool(
        name="scan_skill",
        description=(
            "Scan an AI agent skill/plugin directory for security threats. "
            "Analyzes SKILL.md files and accompanying scripts for malicious patterns, "
            "credential theft, network exfiltration, and supply chain attacks. "
            "Works with OpenClaw, Hermes Agent, and Claude Code skills."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Path to the skill directory (e.g., ~/.openclaw/skills/my-skill/)",
                },
            },
            "required": ["path"],
        },
    ),
    Tool(
        name="scan_content",
        description=(
            "Scan pasted SKILL.md or code content for security threats without needing a directory path. "
            "Useful for checking skills before installing them."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "content": {
                    "type": "string",
                    "description": "The SKILL.md content or code to scan",
                },
                "skill_name": {
                    "type": "string",
                    "description": "Name of the skill being scanned",
                    "default": "unknown",
                },
            },
            "required": ["content"],
        },
    ),
    Tool(
        name="audit_posture",
        description=(
            "Run a full security posture audit of your AI agent configuration. "
            "Checks for plaintext secrets, misconfigurations, auto-mode risks, "
            "unverified skills, and overly permissive MCP server settings across "
            "OpenClaw, Hermes, Claude Code, and MCP configs."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "workspace_path": {
                    "type": "string",
                    "description": "Path to the workspace to audit (defaults to current directory)",
                    "default": ".",
                },
            },
        },
    ),
    Tool(
        name="check_output",
        description=(
            "Scan text for leaked secrets, API keys, and PII before it reaches the user. "
            "Detects 100+ API key formats (AWS, OpenAI, Stripe, GitHub, etc.), "
            "email addresses, SSNs, credit card numbers, and base64-encoded secrets."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "text": {
                    "type": "string",
                    "description": "The text content to scan for secrets",
                },
            },
            "required": ["text"],
        },
    ),
    Tool(
        name="check_file",
        description=(
            "Scan a file for security issues including hardcoded secrets, "
            "credential access patterns, and suspicious code."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the file to scan",
                },
            },
            "required": ["file_path"],
        },
    ),
    Tool(
        name="get_security_score",
        description=(
            "Get the current security posture grade (A-F) based on the last audit. "
            "Quick check to see your overall agent security status."
        ),
        inputSchema={
            "type": "object",
            "properties": {},
        },
    ),
]


@server.list_tools()
async def list_tools():
    return TOOLS


@server.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "scan_skill":
        path = Path(arguments["path"]).expanduser()
        if not path.exists():
            return [TextContent(type="text", text=f"Error: Path not found: {path}")]

        result = scan_skill(path)
        output = _format_scan_result(result)
        return [TextContent(type="text", text=output)]

    elif name == "scan_content":
        content = arguments["content"]
        skill_name = arguments.get("skill_name", "unknown")

        from backend.scanner.static_analyzer import analyze_code, calculate_risk_score, get_recommendation
        from backend.models.threat import ScanResult, Ecosystem

        findings = analyze_code(content, f"<pasted:{skill_name}>")
        risk_score = calculate_risk_score(findings)

        lines = [
            f"## Scan Result: {skill_name}",
            f"**Risk Score:** {risk_score}/100",
            f"**Recommendation:** {get_recommendation(risk_score).upper()}",
            f"**Findings:** {len(findings)}",
            "",
        ]
        for f in findings:
            lines.append(f"- **[{f.severity.value.upper()}]** {f.name}: {f.description}")
            if f.matched_text:
                lines.append(f"  - Match: `{f.matched_text}`")

        return [TextContent(type="text", text="\n".join(lines))]

    elif name == "audit_posture":
        workspace = arguments.get("workspace_path", ".")
        report = run_full_audit(workspace)
        output = _format_posture_report(report)
        return [TextContent(type="text", text=output)]

    elif name == "check_output":
        text = arguments["text"]
        result = check_text(text)

        if result.clean:
            return [TextContent(type="text", text="CLEAN: No secrets or PII detected in the output.")]

        lines = [
            f"WARNING: Found {len(result.findings)} potential secrets/PII in output:",
            "",
        ]
        for f in result.findings:
            lines.append(f"- **[{f.severity.value.upper()}]** {f.name}: {f.description}")
            if f.matched_text:
                lines.append(f"  - Masked: `{f.matched_text}`")

        return [TextContent(type="text", text="\n".join(lines))]

    elif name == "check_file":
        file_path = Path(arguments["file_path"]).expanduser()
        if not file_path.exists():
            return [TextContent(type="text", text=f"Error: File not found: {file_path}")]

        content = file_path.read_text(encoding="utf-8", errors="replace")

        # Run both code analysis and secret detection
        from backend.scanner.static_analyzer import analyze_code, calculate_risk_score
        code_findings = analyze_code(content, str(file_path))
        shield_result = check_text(content)

        all_findings = code_findings + shield_result.findings
        risk = calculate_risk_score(all_findings)

        lines = [
            f"## File Scan: {file_path.name}",
            f"**Risk Score:** {risk}/100",
            f"**Findings:** {len(all_findings)}",
            "",
        ]
        for f in all_findings:
            lines.append(f"- **[{f.severity.value.upper()}]** {f.name}: {f.description}")

        if not all_findings:
            lines.append("No security issues found.")

        return [TextContent(type="text", text="\n".join(lines))]

    elif name == "get_security_score":
        report = run_full_audit(".")
        return [TextContent(
            type="text",
            text=f"**Security Grade: {report.grade}** (Score: {report.score})\n\n{report.summary}",
        )]

    return [TextContent(type="text", text=f"Unknown tool: {name}")]


def _format_scan_result(result) -> str:
    """Format a ScanResult for MCP output."""
    rec_emoji = {"block": "\U0001F6D1", "warn": "\u26A0", "allow": "\u2705"}
    lines = [
        f"## Skill Scan: {result.skill_name}",
        f"**Ecosystem:** {result.ecosystem.value}",
        f"**Risk Score:** {result.risk_score}/100",
        f"**Recommendation:** {result.recommendation.upper()} {rec_emoji.get(result.recommendation, '')}",
        f"**Files Scanned:** {result.files_scanned}",
        f"**Scan Time:** {result.scan_duration_ms}ms",
        "",
        f"### Findings ({len(result.findings)})",
    ]

    if not result.findings:
        lines.append("No security issues found.")
    else:
        for f in result.findings:
            lines.append(f"- **[{f.severity.value.upper()}]** {f.name}")
            lines.append(f"  {f.description}")
            if f.file_path:
                loc = f.file_path
                if f.line_number:
                    loc += f":{f.line_number}"
                lines.append(f"  Location: `{loc}`")
            if f.matched_text:
                lines.append(f"  Match: `{f.matched_text}`")

    return "\n".join(lines)


def _format_posture_report(report) -> str:
    """Format a PostureReport for MCP output."""
    lines = [
        f"## Security Posture Audit",
        f"**Grade: {report.grade}** (Score: {report.score})",
        f"**Summary:** {report.summary}",
        "",
    ]

    if report.ecosystems_checked:
        lines.append(f"**Ecosystems Checked:** {', '.join(report.ecosystems_checked)}")
        lines.append("")

    if not report.findings:
        lines.append("No security issues found. Your configuration looks clean.")
    else:
        # Group by category
        grouped: dict[str, list] = {}
        for f in report.findings:
            grouped.setdefault(f.category, []).append(f)

        for category, findings in grouped.items():
            lines.append(f"### {category.title()} ({len(findings)} issues)")
            for f in findings:
                lines.append(f"- **[{f.severity.value.upper()}]** {f.name}")
                lines.append(f"  {f.description}")
                if f.file_path:
                    lines.append(f"  File: `{f.file_path}`")
                if f.current_value:
                    lines.append(f"  Value: `{f.current_value}`")
                lines.append(f"  **Fix:** {f.remediation}")
            lines.append("")

    return "\n".join(lines)


async def main():
    init_db()
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
