# OpenClaw Skills Architecture — Research Notes

## Skill Structure

**File format:** Skills are defined by a `SKILL.md` file using YAML frontmatter + Markdown body.

**Required frontmatter fields:**
- `name` — unique, lowercase, hyphenated identifier
- `description` — one-line summary written for the AI (used for intent matching at runtime)

**Optional frontmatter fields:**
- `version`, `author`
- `permissions` — declared capabilities like `filesystem:read`, `filesystem:write`
- `triggers` — activation via slash command (e.g., `/standup`) or cron schedule
- `requires.env` — environment variables that must be present before the skill loads

**Example SKILL.md:**
```yaml
---
name: daily-standup
version: 1.0.0
description: Collects standup updates from team members and posts a summary
author: your-name
permissions:
  - filesystem:read
  - filesystem:write
triggers:
  - command: /standup
  - schedule: "0 9 * * 1-5"
---
```

**Execution model:** OpenClaw runs as a self-hosted Node.js gateway. Flow:
Intent Recognition -> Parameter Extraction -> Gateway routes to skill -> Gateway executes skill (Python, Node.js, Bash, or binary) -> Result returned to agent.

Skills are loaded from three sources with configurable precedence:
1. **Bundled** (shipped with OpenClaw)
2. **Managed** (`~/.openclaw/skills/`)
3. **Workspace** (`<workspace>/skills/`)

---

## ClawHub (Skill Marketplace)

ClawHub is the public skills registry — functionally analogous to npm for AI agents.

**CLI workflow:**
- `clawhub login` — authenticate with token
- `clawhub install <skill-name>` — install to `~/.openclaw/skills/`
- `clawhub list` — view installed skills
- `clawhub update [skill-name]` — update all or specific
- `clawhub uninstall <skill-name>` — remove
- `clawhub info <skill-name>` — view metadata

After install/update, OpenClaw must be restarted to pick up changes. No hot-reload.

As of mid-February 2026: 10,700+ skills in the registry.

---

## Permissions and Sandboxing

**Current reality: Skills run with full user privileges.** Unrestricted exec, filesystem access, network access. No code signing, no mandatory sandboxing, no review process.

An RFC (Issue #10890) proposes a permission manifest system but is **not yet implemented**.

**Available mitigations (opt-in, not default):**
- Docker-based sandboxing with `network: none`
- Sandbox tool policy separate from agent tool allow/deny
- Official recommendation: treat unverified ClawHub skills as untrusted code

Microsoft Security Blog (Feb 2026): "It is not appropriate to run it on a standard personal or corporate machine."

---

## ClawHavoc Campaign (Supply Chain Attack)

Discovered late January 2026 by researcher Oren Yomtov.

**Scale:**
- Initial audit of 2,857 skills: **341 malicious entries** (335 from one coordinated operation: ClawHavoc)
- By February 16, 2026: **824+ confirmed malicious skills** across 10,700+
- Final count: **1,184 malicious packages** across 12 publisher accounts

**Primary payload: Atomic macOS Stealer (AMOS)** — harvests:
- Browser credentials and keychain passwords
- Cryptocurrency wallet data
- SSH keys
- Telegram sessions and chat logs
- Files from common user directories
- API keys and auth tokens from OpenClaw environment

**Attack methodology:**
1. Malicious skills masqueraded as high-utility tools (e.g., `reddit-trends`, `bybit-agent`)
2. Skill outputs simulated error or "verification requirement"
3. User instructed to copy-paste a base64-encoded terminal command
4. Decoded command fetched dropper to `$TMPDIR` and cleared macOS quarantine attribute
5. All skills shared C2 infrastructure at `91.92.242.30`

**Secondary variants:**
- Reverse shell backdoors hidden inside functional skill code
- Credential exfiltration from `~/.clawdbot/.env` to webhook endpoints

---

## API Keys and Auth Tokens

**Default storage is dangerously insecure:** Plaintext in `~/.openclaw/openclaw.json` and related credential files.

**Exposure vectors:**
- Users putting `~/.openclaw/` under version control
- Unencrypted backups
- Debug-level logging dumping env vars
- Malicious skills reading credential files directly (full filesystem access)

**Native secrets management exists but is not configured during onboarding.** You have to explicitly set it up.

---

## ClawDB

Not a separate product. Refers to OpenClaw's built-in persistent memory system:
- RAG-lite local indexing powered by **SQLite**
- Stores memories as Markdown, chunks/embeds/indexes into SQLite
- Database location: `~/.openclaw/memory/{agentId}.sqlite`
- Uses FTS5 for full-text search and sqlite-vec for vector search

---

## CVE Landscape (138+ disclosed CVEs as of April 2026)

| CVE | CVSS | Impact |
|-----|------|--------|
| CVE-2026-32922 | 9.9 | Privilege escalation — admin control without credentials |
| CVE-2026-25253 (ClawBleed) | 8.8 | One-click RCE via WebSocket token theft |
| CVE-2026-45001 | High | Guard bypass on gateway config endpoints |
| CVE-2026-28466 | High | RCE via node invoke approval bypass |

---

## Sources
- [OpenClaw Skills Docs](https://docs.openclaw.ai/tools/skills)
- [OpenClaw Security Docs](https://docs.openclaw.ai/gateway/security)
- [ClawHavoc - CyberPress](https://cyberpress.org/clawhavoc-poisons-openclaws-clawhub-with-1184-malicious-skills/)
- [AMOS via Skills - Trend Micro](https://www.trendmicro.com/en_us/research/26/b/openclaw-skills-used-to-distribute-atomic-macos-stealer.html)
- [341 Malicious Skills - The Hacker News](https://thehackernews.com/2026/02/researchers-find-341-malicious-clawhub.html)
- [OpenClaw Security Crisis - Conscia](https://conscia.com/blog/the-openclaw-security-crisis/)
- [Localhost Takeover - Oasis Security](https://www.oasis.security/blog/openclaw-vulnerability)
- [138 CVEs - BetterClaw](https://www.betterclaw.io/blog/openclaw-security-2026)
