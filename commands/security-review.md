Review the current project for AI agent security vulnerabilities.

## Steps

1. **Scan installed skills** — Check all SKILL.md files in:
   - `.claude/skills/` (project)
   - `~/.claude/skills/` (personal)
   - `~/.openclaw/skills/` (if exists)
   - `~/.hermes/skills/` (if exists)
   For each, check for: credential access, network exfiltration, obfuscated code, privilege escalation.

2. **Audit configuration** — Check:
   - `.claude/settings.json` for hooks and MCP servers
   - `.env` files for plaintext secrets
   - `.gitignore` for proper secret exclusion
   - Auto-mode and permission settings

3. **Scan recent code changes** — Run `git diff` and `git diff --cached` to review:
   - Any hardcoded secrets or API keys
   - Insecure credential handling patterns
   - Network calls to external services
   - File access to sensitive directories

4. **Check dependencies** — Review requirements.txt / package.json for:
   - Known vulnerable packages
   - Suspicious or typosquatted package names
   - Packages that don't match the project's purpose

5. **Generate report** — Output a security posture summary:
   - Risk level (CRITICAL / HIGH / MEDIUM / LOW / CLEAN)
   - Numbered findings with severity, description, file location, and fix
   - Overall security grade (A-F)
   - Prioritized remediation checklist

Use the AgentShield MCP tools if available (`scan_skill`, `audit_posture`, `check_output`). Otherwise, perform analysis directly using file reads and pattern matching.
