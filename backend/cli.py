"""
AgentShield CLI — command-line interface for scanning and auditing.

Usage:
  python -m backend.cli scan <path>
  python -m backend.cli posture
  python -m backend.cli shield "text to check"
  python -m backend.cli serve --web
  python -m backend.cli serve --mcp
"""
import sys
from pathlib import Path

import click

# Ensure project root is in path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@click.group()
def cli():
    """AgentShield — The Guardian Agent that watches the watchers."""
    pass


@cli.command()
@click.argument("path")
def scan(path: str):
    """Scan a skill/plugin directory for security threats."""
    from backend.scanner.static_analyzer import scan_skill
    from backend.db.database import init_db

    init_db()

    skill_path = Path(path).expanduser()
    if not skill_path.exists():
        click.echo(f"Error: Path not found: {path}", err=True)
        sys.exit(1)

    click.echo(f"Scanning: {skill_path}")
    result = scan_skill(skill_path)

    # Color-coded output
    score_color = "red" if result.risk_score >= 70 else "yellow" if result.risk_score >= 40 else "green"
    click.echo(f"\nSkill:          {result.skill_name}")
    click.echo(f"Ecosystem:      {result.ecosystem.value}")
    click.secho(f"Risk Score:     {result.risk_score}/100", fg=score_color, bold=True)
    click.secho(f"Recommendation: {result.recommendation.upper()}", fg=score_color, bold=True)
    click.echo(f"Files Scanned:  {result.files_scanned}")
    click.echo(f"Scan Time:      {result.scan_duration_ms}ms")

    if result.findings:
        click.echo(f"\nFindings ({len(result.findings)}):")
        for f in result.findings:
            sev_colors = {"critical": "red", "high": "yellow", "medium": "cyan", "low": "blue"}
            click.secho(f"  [{f.severity.value.upper():8}] ", fg=sev_colors.get(f.severity.value, "white"), nl=False)
            click.echo(f"{f.name}: {f.description}")
            if f.file_path:
                loc = f.file_path
                if f.line_number:
                    loc += f":{f.line_number}"
                click.echo(f"             {loc}")
    else:
        click.secho("\nNo security issues found.", fg="green")


@cli.command()
@click.option("--workspace", "-w", default=".", help="Workspace path to audit")
def posture(workspace: str):
    """Run a security posture audit."""
    from backend.posture.config_auditor import run_full_audit
    from backend.db.database import init_db

    init_db()

    click.echo("Running posture audit...")
    report = run_full_audit(workspace)

    grade_colors = {"A": "green", "B": "green", "C": "yellow", "D": "red", "F": "red"}
    click.secho(f"\nSecurity Grade: {report.grade}", fg=grade_colors.get(report.grade, "white"), bold=True)
    click.echo(f"Score: {report.score}")
    click.echo(f"Summary: {report.summary}")

    if report.findings:
        click.echo(f"\nFindings ({len(report.findings)}):")
        for f in report.findings:
            sev_colors = {"critical": "red", "high": "yellow", "medium": "cyan", "low": "blue"}
            click.secho(f"  [{f.severity.value.upper():8}] ", fg=sev_colors.get(f.severity.value, "white"), nl=False)
            click.echo(f"[{f.category}] {f.name}")
            click.echo(f"             {f.description}")
            click.secho(f"             Fix: {f.remediation}", fg="green")


@cli.command()
@click.argument("text")
def shield(text: str):
    """Check text for leaked secrets and PII."""
    from backend.shield.secret_detector import check_text

    result = check_text(text)

    if result.clean:
        click.secho("CLEAN: No secrets or PII detected.", fg="green")
    else:
        click.secho(f"WARNING: Found {len(result.findings)} issues:", fg="red", bold=True)
        for f in result.findings:
            sev_colors = {"critical": "red", "high": "yellow", "medium": "cyan"}
            click.secho(f"  [{f.severity.value.upper():8}] ", fg=sev_colors.get(f.severity.value, "white"), nl=False)
            click.echo(f"{f.name}: {f.matched_text}")


@cli.group()
def serve():
    """Start AgentShield servers."""
    pass


@serve.command("web")
@click.option("--port", "-p", default=8001, help="Port number")
@click.option("--host", "-h", default="0.0.0.0", help="Host to bind")
def serve_web(port: int, host: str):
    """Start the web API server."""
    import uvicorn
    from backend.db.database import init_db

    init_db()
    click.echo(f"Starting AgentShield API on {host}:{port}")
    uvicorn.run("backend.main:app", host=host, port=port, reload=False)


@serve.command("mcp")
def serve_mcp():
    """Start the MCP server (stdio transport)."""
    import asyncio
    from backend.mcp_server import main

    click.echo("Starting AgentShield MCP server...", err=True)
    asyncio.run(main())


if __name__ == "__main__":
    cli()
