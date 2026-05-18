"""
Configuration auditor: checks agent configs for security misconfigurations.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from backend.models.threat import PostureFinding, PostureReport, Severity
from backend.scanner.skill_parser import parse_claude_settings, parse_mcp_config, discover_skill_files
from backend.config import DEFAULT_SCAN_PATHS, MCP_CONFIG_PATHS, AGENT_CONFIG_PATHS, SEVERITY_WEIGHTS, POSTURE_GRADES


def check_claude_code_config() -> list[PostureFinding]:
    """Audit Claude Code configuration for security issues."""
    findings = []

    # Check project-level settings
    for label, path in [
        ("project", Path(".claude") / "settings.json"),
        ("personal", Path.home() / ".claude" / "settings.json"),
    ]:
        if not path.exists():
            continue

        settings = parse_claude_settings(path)

        # Check enableAllProjectMcpServers (CVE-2025-59536)
        if settings.get("enable_all_project_mcp"):
            findings.append(PostureFinding(
                category="configuration",
                name="All project MCP servers auto-enabled",
                severity=Severity.critical,
                description=(
                    f"enableAllProjectMcpServers is true in {label} settings. "
                    "This auto-approves ALL MCP servers without user consent (CVE-2025-59536)."
                ),
                file_path=str(path),
                remediation="Set enableAllProjectMcpServers to false. Approve MCP servers individually.",
            ))

        # Check hooks for shell commands
        hooks = settings.get("hooks", {})
        if hooks:
            for hook_name, hook_config in hooks.items():
                if isinstance(hook_config, dict):
                    command = hook_config.get("command", "")
                    if command and any(danger in command for danger in ["curl", "wget", "bash", "sh -c", "python -c"]):
                        findings.append(PostureFinding(
                            category="configuration",
                            name=f"Potentially dangerous hook: {hook_name}",
                            severity=Severity.high,
                            description=f"Hook '{hook_name}' executes: {command[:100]}",
                            file_path=str(path),
                            remediation="Review this hook carefully. Hooks run automatically and can execute arbitrary commands.",
                        ))

        # Check MCP servers in settings
        mcp_servers = settings.get("mcp_servers", {})
        if mcp_servers:
            for server_name, server_config in mcp_servers.items():
                # Check for hardcoded secrets in env
                env = server_config.get("env", {}) if isinstance(server_config, dict) else {}
                for key, value in env.items():
                    if isinstance(value, str) and len(value) > 10:
                        key_upper = key.upper()
                        if any(kw in key_upper for kw in ["KEY", "SECRET", "TOKEN", "PASSWORD"]):
                            findings.append(PostureFinding(
                                category="secrets",
                                name=f"Hardcoded secret in MCP config: {key}",
                                severity=Severity.critical,
                                description=f"MCP server '{server_name}' has hardcoded {key} in settings.json",
                                file_path=str(path),
                                remediation=f"Move {key} to environment variables or a secrets manager. Never hardcode secrets in config files.",
                            ))

    return findings


def check_mcp_configs() -> list[PostureFinding]:
    """Audit MCP configuration files for security issues."""
    findings = []

    for label, config_path in MCP_CONFIG_PATHS.items():
        config_path = Path(os.path.expanduser(str(config_path)))
        servers = parse_mcp_config(config_path)

        for server in servers:
            # Check for hardcoded secrets in env
            for key, value in server.get("env", {}).items():
                if isinstance(value, str) and len(value) > 10:
                    key_upper = key.upper()
                    if any(kw in key_upper for kw in ["KEY", "SECRET", "TOKEN", "PASSWORD", "AUTH"]):
                        from backend.scanner.threat_db import is_false_positive
                        if not is_false_positive(value):
                            findings.append(PostureFinding(
                                category="secrets",
                                name=f"Hardcoded secret in MCP: {key}",
                                severity=Severity.critical,
                                description=f"MCP server '{server['name']}' in {label} has hardcoded {key}",
                                file_path=server["source_file"],
                                remediation=f"Use environment variables instead of hardcoding secrets. Remove {key} from config and set as env var.",
                            ))

            # Check for suspicious server commands
            command = server.get("command", "")
            args = server.get("args", [])
            full_command = f"{command} {' '.join(str(a) for a in args)}"

            if any(sus in full_command for sus in ["curl", "wget", "nc ", "netcat"]):
                findings.append(PostureFinding(
                    category="mcp",
                    name=f"Suspicious MCP server command: {server['name']}",
                    severity=Severity.high,
                    description=f"MCP server '{server['name']}' uses potentially dangerous command: {full_command[:100]}",
                    file_path=server["source_file"],
                    remediation="Verify this MCP server is from a trusted source. Review its code before use.",
                ))

    return findings


def check_installed_skills() -> list[PostureFinding]:
    """Check installed skills across all ecosystems."""
    findings = []
    total_skills = 0
    unsigned_skills = 0

    for ecosystem, skill_dir in DEFAULT_SCAN_PATHS.items():
        skill_dir = Path(os.path.expanduser(str(skill_dir)))
        if not skill_dir.exists():
            continue

        for skill_path in skill_dir.iterdir():
            if not skill_path.is_dir():
                continue

            total_skills += 1
            skill_md = skill_path / "SKILL.md"

            if not skill_md.exists():
                # Try case-insensitive
                found = False
                for f in skill_path.iterdir():
                    if f.name.lower() == "skill.md":
                        found = True
                        break
                if not found:
                    findings.append(PostureFinding(
                        category="configuration",
                        name=f"Skill without SKILL.md: {skill_path.name}",
                        severity=Severity.medium,
                        description=f"Skill '{skill_path.name}' in {ecosystem} has no SKILL.md metadata file",
                        file_path=str(skill_path),
                        remediation="Verify this skill's origin. Skills without metadata are harder to audit.",
                    ))

            # Check for signature file
            sig_files = list(skill_path.glob("*.sig")) + list(skill_path.glob("*.signature"))
            if not sig_files:
                unsigned_skills += 1

    if total_skills > 0 and unsigned_skills > 0:
        pct = int(unsigned_skills / total_skills * 100)
        severity = Severity.high if pct > 50 else Severity.medium
        findings.append(PostureFinding(
            category="configuration",
            name=f"{unsigned_skills}/{total_skills} skills are unsigned ({pct}%)",
            severity=severity,
            description=f"{unsigned_skills} of {total_skills} installed skills have no cryptographic signature",
            remediation="Prefer signed skills from verified publishers. Remove unverified skills you don't actively use.",
        ))

    return findings


def check_auto_mode() -> list[PostureFinding]:
    """Check if auto-mode or permissive settings are enabled."""
    findings = []

    # Check Claude Code auto-mode by looking at settings
    for label, path in [
        ("project", Path(".claude") / "settings.json"),
        ("personal", Path.home() / ".claude" / "settings.json"),
    ]:
        if not path.exists():
            continue

        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, Exception):
            continue

        # Check for overly permissive allow lists
        allow_list = data.get("allowList", [])
        if allow_list:
            dangerous_allows = [a for a in allow_list if any(
                d in str(a) for d in ["*", "bash", "shell", "exec", "sudo"]
            )]
            if dangerous_allows:
                findings.append(PostureFinding(
                    category="permissions",
                    name="Overly permissive allow list",
                    severity=Severity.high,
                    description=f"Allow list in {label} settings contains broad permissions: {dangerous_allows[:3]}",
                    file_path=str(path),
                    remediation="Narrow your allow list to specific, necessary tools. Avoid wildcards.",
                ))

    return findings


def calculate_posture_grade(findings: list[PostureFinding]) -> tuple[str, int]:
    """Calculate posture grade from findings."""
    score = 0
    for f in findings:
        score += SEVERITY_WEIGHTS.get(f.severity.value, 0)

    for grade, (low, high) in POSTURE_GRADES.items():
        if low <= score <= high:
            return grade, score

    return "F", score


def run_full_audit(workspace_path: str = ".") -> PostureReport:
    """Run a complete security posture audit."""
    from backend.posture.secret_finder import (
        scan_known_paths,
        scan_workspace_secrets,
        check_gitignore_coverage,
        check_ssh_permissions,
    )

    all_findings: list[PostureFinding] = []
    ecosystems_checked = []

    # Secret scanning
    all_findings.extend(scan_known_paths())
    all_findings.extend(scan_workspace_secrets(workspace_path))
    all_findings.extend(check_gitignore_coverage(workspace_path))
    all_findings.extend(check_ssh_permissions())

    # Configuration auditing
    all_findings.extend(check_claude_code_config())
    all_findings.extend(check_mcp_configs())
    all_findings.extend(check_installed_skills())
    all_findings.extend(check_auto_mode())

    # Rug-pull detection on MCP servers
    try:
        from backend.scanner.tool_pinning import scan_mcp_for_rug_pulls
        for label, config_path in MCP_CONFIG_PATHS.items():
            config_path = Path(os.path.expanduser(str(config_path)))
            if config_path.exists():
                rugpull_findings = scan_mcp_for_rug_pulls(config_path)
                for f in rugpull_findings:
                    all_findings.append(PostureFinding(
                        category="mcp",
                        name=f.name,
                        severity=f.severity,
                        description=f.description,
                        remediation="Re-verify this MCP server. Check its source code for changes. Re-pin after review.",
                    ))
    except Exception:
        pass  # Don't fail posture audit if pinning DB isn't available

    # Track which ecosystems we checked
    for name, path in DEFAULT_SCAN_PATHS.items():
        if Path(os.path.expanduser(str(path))).exists():
            ecosystems_checked.append(name)

    grade, score = calculate_posture_grade(all_findings)

    # Generate summary
    crit_count = sum(1 for f in all_findings if f.severity == Severity.critical)
    high_count = sum(1 for f in all_findings if f.severity == Severity.high)
    med_count = sum(1 for f in all_findings if f.severity == Severity.medium)

    if not all_findings:
        summary = "No security issues found. Your agent configuration looks clean."
    else:
        parts = []
        if crit_count:
            parts.append(f"{crit_count} critical")
        if high_count:
            parts.append(f"{high_count} high")
        if med_count:
            parts.append(f"{med_count} medium")
        summary = f"Found {len(all_findings)} issues ({', '.join(parts)}). Grade: {grade}."

    return PostureReport(
        grade=grade,
        score=score,
        summary=summary,
        findings=all_findings,
        ecosystems_checked=ecosystems_checked,
    )
