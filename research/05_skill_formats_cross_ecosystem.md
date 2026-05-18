# Skill Formats Across AI Agent Ecosystems — Research Notes

## The Key Finding: SKILL.md Is the Universal Format

OpenClaw, Hermes Agent, and Claude Code all converged on the same base format: **SKILL.md** with YAML frontmatter + Markdown body + optional scripts/assets.

This means a single unified parser can scan skills across all three ecosystems.

---

## OpenClaw Skills

**Location:** `~/.openclaw/skills/` (managed) or `<workspace>/skills/` (workspace)
**Registry:** ClawHub (`clawhub install <name>`)
**Format:**
```yaml
---
name: daily-standup
version: 1.0.0
description: Collects standup updates from team members
author: your-name
permissions:
  - filesystem:read
  - filesystem:write
triggers:
  - command: /standup
  - schedule: "0 9 * * 1-5"
requires:
  env:
    - SLACK_TOKEN
---
```
**Execution:** Node.js gateway routes to scripts (Python, Node, Bash, binaries)
**Sandboxing:** None by default (full user privileges)
**Unique fields:** `permissions`, `triggers`, `requires.env`

---

## Hermes Agent Skills

**Location:** `~/.hermes/skills/`
**Registry:** "Taps" — GitHub repositories (no centralized registry like ClawHub)
**Format:**
```yaml
---
name: my-skill
description: Brief description of what this skill does
version: 1.0.0
metadata:
  hermes:
    tags: [my-tag, automation]
  category: my-category
---
```
**Directory structure:**
```
my-skill/
├── SKILL.md          # Required
├── scripts/          # Helper scripts
├── references/       # Supporting docs (api-docs.md, examples.md)
├── templates/        # Config templates
└── assets/           # Other files
```
**Content sections:** "When to Use", "Procedure" (numbered steps), "Pitfalls", "Verification"
**Self-improving:** Hermes can create and modify its own skills based on experience
**Unique fields:** `metadata.hermes.tags`, `category`

---

## Claude Code Skills

**Location:** `~/.claude/skills/` (personal) or `.claude/skills/` (project, shared via git)
**Registry:** None — manual creation or community sharing
**Format:**
```yaml
---
name: my-skill
description: Brief description (critical — Claude reads this for intent matching)
---
```
**Intent matching:** Claude scans name + description (~100 tokens per skill). Full instructions load only when matched (~5k tokens max).
**Unique:** Description field is the primary routing mechanism. Claude Code also has:
- `.claude/commands/*.md` — custom slash commands (similar concept, different location)
- `.claude/settings.json` — hooks, MCP server configs, permissions
**Unique fields:** Minimal frontmatter; relies on description quality

---

## MCP Servers (Different Format)

**Config location:** Varies by client:
- Claude Desktop: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Cursor: `.cursor/mcp.json`
- VS Code: `.vscode/mcp.json`
**Format:** JSON manifest (`manifest.json`)
```json
{
  "mcpServers": {
    "server-name": {
      "command": "npx",
      "args": ["-y", "server-package"],
      "env": {
        "API_KEY": "sk-..."
      }
    }
  }
}
```
**Key fields:** Tool name, description, commands/functions, parameters/types, scopes/permissions
**Newer format:** `.mcpb` bundles with OS keychain storage for secrets, automatic updates
**Threats:** Tool poisoning (hidden instructions in descriptions), rug pulls (behavior change after approval), supply chain poisoning

---

## Unified Scanner Strategy

### What We Parse

| Source | Format | Parser |
|---|---|---|
| `~/.openclaw/skills/*/SKILL.md` | YAML + Markdown | Unified SKILL.md parser |
| `~/.hermes/skills/*/SKILL.md` | YAML + Markdown | Same parser |
| `~/.claude/skills/*/SKILL.md` | YAML + Markdown | Same parser |
| `.claude/commands/*.md` | Markdown (with optional frontmatter) | Variant parser |
| `.claude/settings.json` | JSON | JSON parser (check hooks, MCP configs) |
| MCP config files | JSON | JSON parser (check for hardcoded secrets, tool descriptions) |
| Accompanying scripts (`*.py`, `*.js`, `*.sh`) | Code | AST/pattern analysis |

### Threat Patterns (Universal Across All Ecosystems)

All ecosystems share the same threat patterns:
1. **Credential access** — reading key files, env vars, config directories
2. **Network exfiltration** — HTTP calls to unknown domains
3. **Code execution** — dynamic code execution, subprocess calls
4. **File system abuse** — writing to shell profiles, /tmp payloads
5. **Privilege escalation** — sudo, permission modifications
6. **Obfuscation** — base64 encoding, string concatenation to hide payloads
7. **Prompt injection in descriptions** — hidden instructions in tool/skill descriptions

---

## Existing Scanners (Competition)

### Snyk agent-scan
- GitHub: github.com/snyk/agent-scan
- Detects 15+ risks across MCP servers AND agent skills
- Threats: prompt injection, tool poisoning, tool shadowing, malware payloads, credential handling, hardcoded secrets
- **Limitation:** CLI-only, no dashboard, no runtime monitoring, no credential vault

### mcprotect.dev
- Scans Claude, Cursor, VS Code MCP configs
- Detects hardcoded secrets, excessive permissions, supply chain risks
- **Limitation:** MCP-only, doesn't scan OpenClaw/Hermes skills

### Enkrypt AI MCP Scan
- Identifies prompt injection, command injection, code injection, path traversal, data exfiltration
- **Limitation:** MCP-focused

### mcp-scan (Invariant Labs)
- Standard MCP security scanner
- Tool poisoning, rug pulls, cross-origin escalation, prompt injection
- **Limitation:** MCP-only

### Our Differentiator
- **Multi-ecosystem:** One tool scans OpenClaw + Hermes + Claude Code + MCP (competitors do 1-2)
- **5-layer defense:** Scan + audit + monitor + output filter + credential proxy (competitors do 1)
- **Guardian Agent:** AI-powered reasoning about threats, not just regex
- **Dashboard:** Visual security posture, not just CLI output
- **Credential vault:** Solves the root cause, not just detection

---

## Sources
- [Hermes Agent Skills Docs](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills)
- [Creating Hermes Skills](https://hermes-agent.nousresearch.com/docs/developer-guide/creating-skills)
- [Claude Code Skills Docs](https://code.claude.com/docs/en/skills)
- [Claude Code Skills Guide - BuildFastWithAI](https://www.buildfastwithai.com/blogs/claude-skills-complete-guide-2026)
- [MCPB Format Reference](https://www.mcpbundles.com/docs/concepts/mcpb-files)
- [Snyk agent-scan](https://github.com/snyk/agent-scan)
- [mcprotect.dev](https://mcprotect.dev/)
- [MCP Server Audit Guide](https://www.practical-devsecops.com/mcp-server-security-misconfigurations-audit-guide/)
