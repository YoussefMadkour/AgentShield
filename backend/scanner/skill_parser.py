"""
Unified parser for AI agent skills across OpenClaw, Hermes, and Claude Code.
Also parses MCP server configurations and .claude/settings.json.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

from backend.models.threat import Ecosystem, SkillMetadata


def detect_ecosystem(path: Path, frontmatter: dict) -> Ecosystem:
    """Detect which ecosystem a skill belongs to based on path and frontmatter."""
    path_str = str(path)

    if ".openclaw" in path_str or "clawhub" in path_str:
        return Ecosystem.openclaw
    if ".hermes" in path_str:
        return Ecosystem.hermes
    if ".claude" in path_str:
        return Ecosystem.claude_code

    # Check frontmatter hints
    if "metadata" in frontmatter and "hermes" in frontmatter.get("metadata", {}):
        return Ecosystem.hermes
    if "permissions" in frontmatter or "triggers" in frontmatter:
        return Ecosystem.openclaw
    if frontmatter.get("name") and frontmatter.get("description") and len(frontmatter) <= 3:
        return Ecosystem.claude_code  # Claude Code skills have minimal frontmatter

    return Ecosystem.unknown


def parse_skill_md(file_path: str | Path) -> SkillMetadata:
    """Parse a SKILL.md file and extract metadata + body content."""
    file_path = Path(file_path)
    if not file_path.exists():
        raise FileNotFoundError(f"SKILL.md not found: {file_path}")

    content = file_path.read_text(encoding="utf-8", errors="replace")

    # Split YAML frontmatter from body
    frontmatter = {}
    body = content
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            try:
                frontmatter = yaml.safe_load(parts[1]) or {}
            except yaml.YAMLError:
                frontmatter = {}
            body = parts[2].strip()

    ecosystem = detect_ecosystem(file_path, frontmatter)

    # Extract fields with ecosystem-aware logic
    name = frontmatter.get("name", file_path.parent.name)
    description = frontmatter.get("description", "")
    version = str(frontmatter.get("version", ""))
    author = frontmatter.get("author", "")

    # OpenClaw specific
    permissions = frontmatter.get("permissions", [])
    triggers = frontmatter.get("triggers", [])
    env_reqs = []
    if "requires" in frontmatter and isinstance(frontmatter["requires"], dict):
        env_reqs = frontmatter["requires"].get("env", [])

    # Hermes specific
    tags = []
    category = ""
    metadata = frontmatter.get("metadata", {})
    if isinstance(metadata, dict):
        hermes_meta = metadata.get("hermes", {})
        if isinstance(hermes_meta, dict):
            tags = hermes_meta.get("tags", [])
        category = metadata.get("category", "")

    return SkillMetadata(
        name=name,
        description=description if isinstance(description, str) else str(description),
        version=version,
        author=author,
        ecosystem=ecosystem,
        permissions=permissions if isinstance(permissions, list) else [],
        triggers=triggers if isinstance(triggers, list) else [],
        env_requirements=env_reqs if isinstance(env_reqs, list) else [],
        tags=tags if isinstance(tags, list) else [],
        category=category,
        raw_frontmatter=frontmatter,
        body_content=body,
        file_path=str(file_path),
    )


def discover_skill_files(skill_dir: str | Path) -> list[Path]:
    """Find all scannable files in a skill directory."""
    skill_dir = Path(skill_dir)
    if not skill_dir.exists():
        return []

    scannable_extensions = {
        ".py", ".js", ".ts", ".sh", ".bash", ".zsh",
        ".rb", ".pl", ".php", ".go", ".rs",
        ".md", ".yaml", ".yml", ".json", ".toml",
    }

    files = []
    for f in skill_dir.rglob("*"):
        if f.is_file() and f.suffix.lower() in scannable_extensions:
            # Skip node_modules, __pycache__, .git
            parts = f.parts
            if any(skip in parts for skip in ("node_modules", "__pycache__", ".git", "venv")):
                continue
            files.append(f)

    return sorted(files)


def read_file_safe(file_path: Path, max_size: int = 1_000_000) -> str:
    """Read a file safely, handling encoding issues and size limits."""
    if not file_path.exists():
        return ""
    if file_path.stat().st_size > max_size:
        return ""  # Skip files larger than 1MB
    try:
        return file_path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""


def parse_mcp_config(config_path: str | Path) -> list[dict]:
    """Parse an MCP configuration file and extract server definitions."""
    config_path = Path(config_path)
    if not config_path.exists():
        return []

    try:
        data = json.loads(config_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, Exception):
        return []

    servers = []
    mcp_servers = data.get("mcpServers", data.get("mcp_servers", {}))
    if isinstance(mcp_servers, dict):
        for name, config in mcp_servers.items():
            servers.append({
                "name": name,
                "command": config.get("command", ""),
                "args": config.get("args", []),
                "env": config.get("env", {}),
                "source_file": str(config_path),
            })

    return servers


def parse_claude_settings(settings_path: str | Path) -> dict:
    """Parse .claude/settings.json and extract security-relevant config."""
    settings_path = Path(settings_path)
    if not settings_path.exists():
        return {}

    try:
        data = json.loads(settings_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, Exception):
        return {}

    result = {
        "hooks": data.get("hooks", {}),
        "mcp_servers": data.get("mcpServers", {}),
        "permissions": data.get("permissions", {}),
        "allow_list": data.get("allowList", []),
        "deny_list": data.get("denyList", []),
        "enable_all_project_mcp": data.get("enableAllProjectMcpServers", False),
        "source_file": str(settings_path),
    }

    return result


def scan_skill_directory(skill_dir: str | Path) -> tuple[SkillMetadata | None, list[tuple[Path, str]]]:
    """
    Scan a skill directory: parse SKILL.md metadata and read all files.
    Returns (metadata, [(file_path, file_content), ...]).
    """
    skill_dir = Path(skill_dir)

    # Find SKILL.md
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        # Try case-insensitive
        for f in skill_dir.iterdir():
            if f.name.lower() == "skill.md":
                skill_md = f
                break

    metadata = None
    if skill_md.exists():
        metadata = parse_skill_md(skill_md)

    # Read all scannable files
    files = discover_skill_files(skill_dir)
    file_contents = [(f, read_file_safe(f)) for f in files]
    file_contents = [(f, c) for f, c in file_contents if c]  # Remove empty

    return metadata, file_contents
