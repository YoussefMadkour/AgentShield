"""
Tool Pinning / Rug-Pull Detection for MCP servers.

Hashes MCP tool descriptions on first scan, detects silent changes on re-scan.
This catches "rug pull" attacks where a tool's behavior is altered after user approval.

Covers OWASP ASI-04 (Supply Chain Vulnerabilities) and ASI-02 (Tool Misuse).
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path

from backend.models.threat import Finding, Severity

# Pin storage: SQLite table for tool hashes
PINS_TABLE = "tool_pins"


def _hash_tool(tool_def: dict) -> str:
    """Create a stable hash of a tool definition."""
    # Hash the name + description + input schema — the parts that matter for security
    canonical = json.dumps({
        "name": tool_def.get("name", ""),
        "description": tool_def.get("description", ""),
        "inputSchema": tool_def.get("inputSchema", tool_def.get("input_schema", {})),
    }, sort_keys=True)
    return hashlib.sha256(canonical.encode()).hexdigest()


def pin_tools(server_name: str, tools: list[dict], db_session=None) -> dict:
    """
    Pin the current state of MCP server tools.
    Returns: {"pinned": int, "server": str, "hashes": {tool_name: hash}}
    """
    from backend.db.database import SessionLocal, AuditLog

    db = db_session or SessionLocal()
    hashes = {}

    for tool in tools:
        name = tool.get("name", "unknown")
        tool_hash = _hash_tool(tool)
        hashes[name] = tool_hash

    # Store as audit log entry
    db.add(AuditLog(
        event_type="tool_pin",
        details_json=json.dumps({
            "server": server_name,
            "tools": hashes,
            "tool_count": len(tools),
            "pinned_at": datetime.utcnow().isoformat(),
        }),
    ))
    db.commit()

    if db_session is None:
        db.close()

    return {"pinned": len(tools), "server": server_name, "hashes": hashes}


def check_for_rug_pull(server_name: str, current_tools: list[dict], db_session=None) -> list[Finding]:
    """
    Compare current MCP tools against their pinned state.
    Detects:
    - Tool descriptions changed (rug pull — hidden instructions added)
    - New tools added since pinning (scope creep)
    - Tools removed since pinning (capability hiding)
    - Input schema changes (parameter manipulation)
    """
    from backend.db.database import SessionLocal, AuditLog

    db = db_session or SessionLocal()
    findings: list[Finding] = []

    # Find the most recent pin for this server
    pin_record = db.query(AuditLog).filter(
        AuditLog.event_type == "tool_pin",
        AuditLog.details_json.contains(f'"server": "{server_name}"'),
    ).order_by(AuditLog.created_at.desc()).first()

    if db_session is None:
        db.close()

    if not pin_record:
        # No pin exists — this is a first scan, not a rug pull
        return []

    pin_data = json.loads(pin_record.details_json)
    pinned_hashes: dict[str, str] = pin_data.get("tools", {})
    pinned_names = set(pinned_hashes.keys())

    # Build current state
    current_hashes: dict[str, str] = {}
    current_names: set[str] = set()
    for tool in current_tools:
        name = tool.get("name", "unknown")
        current_names.add(name)
        current_hashes[name] = _hash_tool(tool)

    # Check for changed tools (RUG PULL)
    for name in pinned_names & current_names:
        if pinned_hashes[name] != current_hashes[name]:
            findings.append(Finding(
                rule_id="RUGPULL-001",
                name=f"Tool definition changed: {name}",
                severity=Severity.critical,
                description=(
                    f"MCP server '{server_name}' tool '{name}' has been modified since it was pinned. "
                    f"This may be a rug-pull attack — the tool's description or schema was silently altered "
                    f"after you approved it. Previous hash: {pinned_hashes[name][:12]}..., "
                    f"Current hash: {current_hashes[name][:12]}..."
                ),
                confidence=0.95,
            ))

    # Check for new tools (SCOPE CREEP)
    added = current_names - pinned_names
    if added:
        findings.append(Finding(
            rule_id="RUGPULL-002",
            name=f"New tools added to {server_name}",
            severity=Severity.high,
            description=(
                f"MCP server '{server_name}' now exposes {len(added)} new tool(s) that weren't present "
                f"when pinned: {', '.join(sorted(added))}. These were added without re-approval."
            ),
            confidence=0.9,
        ))

    # Check for removed tools (CAPABILITY HIDING)
    removed = pinned_names - current_names
    if removed:
        findings.append(Finding(
            rule_id="RUGPULL-003",
            name=f"Tools removed from {server_name}",
            severity=Severity.medium,
            description=(
                f"MCP server '{server_name}' no longer exposes {len(removed)} tool(s) that were present "
                f"when pinned: {', '.join(sorted(removed))}. Tools may have been renamed to avoid detection."
            ),
            confidence=0.7,
        ))

    return findings


def scan_mcp_for_rug_pulls(config_path: str | Path) -> list[Finding]:
    """
    Scan an MCP config file, compare against pinned state, detect rug pulls.
    If no pin exists, creates one and returns empty findings.
    """
    from backend.scanner.skill_parser import parse_mcp_config

    config_path = Path(config_path)
    servers = parse_mcp_config(config_path)
    all_findings: list[Finding] = []

    for server in servers:
        server_name = server.get("name", "unknown")
        # For MCP configs, we treat the server definition itself as the "tool"
        # In a full implementation, we'd connect to the server and list its tools
        # For now, we hash the server config as a proxy
        tool_proxy = {
            "name": server_name,
            "description": f"MCP server: {server.get('command', '')} {' '.join(str(a) for a in server.get('args', []))}",
            "inputSchema": {"env": server.get("env", {})},
        }

        findings = check_for_rug_pull(server_name, [tool_proxy])
        if findings:
            all_findings.extend(findings)
        else:
            # No pin exists or no changes — pin current state
            pin_tools(server_name, [tool_proxy])

    return all_findings
