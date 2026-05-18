"""
Secret finder: scans filesystem paths for plaintext secrets in config files.
"""
from __future__ import annotations

import os
from pathlib import Path

from backend.models.threat import PostureFinding, Severity
from backend.scanner.threat_db import API_KEY_PATTERNS, is_false_positive, shannon_entropy, HIGH_ENTROPY_THRESHOLD, MIN_ENTROPY_LENGTH


# Paths to scan for secrets
SECRETS_SCAN_PATHS = [
    ("~/.openclaw/openclaw.json", "OpenClaw config"),
    ("~/.openclaw/.env", "OpenClaw env"),
    ("~/.clawdbot/.env", "Clawdbot env"),
    ("~/.hermes/config.json", "Hermes config"),
    ("~/.hermes/.env", "Hermes env"),
    ("~/.claude/credentials.json", "Claude credentials"),
    ("~/.aws/credentials", "AWS credentials"),
    ("~/.aws/config", "AWS config"),
    ("~/.ssh/config", "SSH config"),
    ("~/.docker/config.json", "Docker config"),
    ("~/.npmrc", "npm config"),
    ("~/.pypirc", "PyPI config"),
    ("~/.netrc", "netrc"),
    ("~/.git-credentials", "Git credentials"),
    ("~/.kube/config", "Kubernetes config"),
]

# Also scan workspace-relative paths
WORKSPACE_SCAN_PATTERNS = [
    ".env",
    ".env.local",
    ".env.production",
    ".env.development",
    "*.env",
    "config.json",
    "secrets.json",
    "credentials.json",
]


def _mask_secret(value: str) -> str:
    """Mask a secret, showing only first 4 and last 4 chars."""
    if len(value) <= 12:
        return value[:4] + "****"
    return value[:4] + "****" + value[-4:]


def scan_file_for_secrets(file_path: Path, label: str = "") -> list[PostureFinding]:
    """Scan a single file for plaintext secrets."""
    findings = []

    if not file_path.exists() or not file_path.is_file():
        return findings

    try:
        content = file_path.read_text(encoding="utf-8", errors="replace")
    except (PermissionError, OSError):
        return findings

    if not content.strip():
        return findings

    lines = content.split("\n")

    for line_num, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped.startswith("//"):
            continue

        # Check against API key patterns
        for key_pattern in API_KEY_PATTERNS:
            compiled = key_pattern["compiled"]
            for match in compiled.finditer(line):
                matched_text = match.group(0).strip()
                if is_false_positive(matched_text):
                    continue

                findings.append(PostureFinding(
                    category="secrets",
                    name=f"Plaintext {key_pattern['name']}",
                    severity=Severity(key_pattern["severity"]),
                    description=f"Found {key_pattern['name']} in {label or file_path.name}",
                    file_path=str(file_path),
                    line_number=line_num,
                    remediation=f"Move this secret to an encrypted vault or secrets manager. Remove from {file_path.name} and rotate the key.",
                    current_value=_mask_secret(matched_text),
                ))

        # Check for high-entropy values in key=value assignments
        if "=" in stripped:
            parts = stripped.split("=", 1)
            if len(parts) == 2:
                key_name = parts[0].strip().strip("'\"").upper()
                value = parts[1].strip().strip("'\"")
                # Only check values for keys that look like secrets
                secret_keywords = {"KEY", "SECRET", "TOKEN", "PASSWORD", "CREDENTIAL", "AUTH", "API"}
                if any(kw in key_name for kw in secret_keywords) and len(value) >= MIN_ENTROPY_LENGTH:
                    entropy = shannon_entropy(value)
                    if entropy >= HIGH_ENTROPY_THRESHOLD and not is_false_positive(value):
                        findings.append(PostureFinding(
                            category="secrets",
                            name=f"High-entropy secret: {key_name}",
                            severity=Severity.high,
                            description=f"Variable '{key_name}' contains a high-entropy value (likely a real secret)",
                            file_path=str(file_path),
                            line_number=line_num,
                            remediation=f"Move '{key_name}' to a secrets manager. Do not store in plaintext files.",
                            current_value=_mask_secret(value),
                        ))

    return findings


def scan_known_paths() -> list[PostureFinding]:
    """Scan all known credential file paths for secrets."""
    findings = []

    for path_str, label in SECRETS_SCAN_PATHS:
        path = Path(os.path.expanduser(path_str))
        file_findings = scan_file_for_secrets(path, label)
        findings.extend(file_findings)

    return findings


def scan_workspace_secrets(workspace_path: str = ".") -> list[PostureFinding]:
    """Scan workspace directory for .env and config files with secrets."""
    findings = []
    workspace = Path(workspace_path)

    for pattern in WORKSPACE_SCAN_PATTERNS:
        if "*" in pattern:
            for match in workspace.glob(pattern):
                findings.extend(scan_file_for_secrets(match, f"workspace {match.name}"))
        else:
            target = workspace / pattern
            if target.exists():
                findings.extend(scan_file_for_secrets(target, f"workspace {pattern}"))

    return findings


def check_gitignore_coverage(workspace_path: str = ".") -> list[PostureFinding]:
    """Check if .env and secret files are in .gitignore."""
    findings = []
    workspace = Path(workspace_path)
    gitignore = workspace / ".gitignore"

    if not gitignore.exists():
        # Check if it's a git repo
        if (workspace / ".git").exists():
            findings.append(PostureFinding(
                category="secrets",
                name="Missing .gitignore",
                severity=Severity.high,
                description="Git repository has no .gitignore file. Secrets may be committed.",
                file_path=str(workspace),
                remediation="Create a .gitignore file and add: .env, *.key, credentials*, secrets*",
            ))
        return findings

    gitignore_content = gitignore.read_text(encoding="utf-8", errors="replace")
    required_patterns = [".env", "*.key", "credentials"]

    for env_file in workspace.glob(".env*"):
        if env_file.name not in gitignore_content and ".env" not in gitignore_content:
            findings.append(PostureFinding(
                category="secrets",
                name=f"{env_file.name} not in .gitignore",
                severity=Severity.critical,
                description=f"{env_file.name} exists but is not excluded by .gitignore. Secrets may be committed to git.",
                file_path=str(env_file),
                remediation=f"Add '{env_file.name}' to .gitignore immediately. Check git history for committed secrets.",
            ))

    return findings


def check_ssh_permissions() -> list[PostureFinding]:
    """Check SSH directory and key file permissions."""
    findings = []
    ssh_dir = Path.home() / ".ssh"

    if not ssh_dir.exists():
        return findings

    # Check directory permissions
    try:
        mode = oct(ssh_dir.stat().st_mode)[-3:]
        if mode != "700":
            findings.append(PostureFinding(
                category="permissions",
                name="SSH directory permissions too open",
                severity=Severity.high,
                description=f"~/.ssh directory has permissions {mode} (should be 700)",
                file_path=str(ssh_dir),
                remediation="Run: chmod 700 ~/.ssh",
                current_value=mode,
            ))
    except OSError:
        pass

    # Check private key permissions
    for key_file in ssh_dir.iterdir():
        if key_file.name.startswith("id_") and not key_file.name.endswith(".pub"):
            try:
                mode = oct(key_file.stat().st_mode)[-3:]
                if mode != "600":
                    findings.append(PostureFinding(
                        category="permissions",
                        name=f"SSH key {key_file.name} permissions too open",
                        severity=Severity.critical,
                        description=f"{key_file.name} has permissions {mode} (should be 600)",
                        file_path=str(key_file),
                        remediation=f"Run: chmod 600 {key_file}",
                        current_value=mode,
                    ))
            except OSError:
                pass

    return findings
