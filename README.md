<p align="center">
  <img src="assets/banner.png" alt="AgentShield Banner" width="100%" />
</p>

# AgentShield

**The Guardian Agent that watches the watchers.**

AgentShield is the first complete AI agent security platform — 5 defense layers, 33 OWASP-mapped detection rules, 100+ API key patterns, a built-in red team simulator, and an encrypted credential vault. All detection logic is ours. No third-party black boxes.

It scans skills across **OpenClaw, Hermes Agent, and Claude Code**, audits your configuration, catches secrets leaking in agent outputs, proxies credentials so agents never see raw keys, and lets you fire 16 adversarial attacks to prove it all works.

> 88% of enterprises had AI agent security incidents last year. 1,184 malicious skills were found in OpenClaw's ClawHub. 94.4% of LLM agents are vulnerable to prompt injection. AgentShield is the security layer the AI agent ecosystem is missing.

<p align="center">
  <img src="assets/screenshots/dashboard.png" alt="AgentShield Dashboard" width="90%" />
  <br/>
  <em>Security dashboard — posture grade, scan history, and threat stats at a glance</em>
</p>

---

## Why AgentShield?

Every existing tool covers one piece. AgentShield covers the full lifecycle:

```
Snyk agent-scan     = scan only (no vault, no output scanning, no red team)
Microsoft AGT       = enterprise governance (no skill scanning, no vault)
Infisical Vault     = credentials only (no scanning at all)
mcp-scan            = MCP only (no multi-ecosystem, no posture grading)
```

**AgentShield = GATE + POSTURE + SHIELD + VAULT + RED TEAM in one tool.**

---

## The 5 Security Layers

```
  LAYER 1: GATE       Scan skills/plugins BEFORE they activate
              |
  LAYER 2: POSTURE    Audit agent configs, find plaintext secrets, grade A-F
              |
  LAYER 3: SHIELD     Catch leaked secrets and PII in agent outputs
              |
  LAYER 4: VAULT      Proxy API calls — agents never see raw credentials
              |
  LAYER 5: RED TEAM   Fire 16 adversarial attacks to validate detection
```

### GATE — Skill/Plugin Scanner
Scans `SKILL.md` files and code across OpenClaw, Hermes Agent, and Claude Code for:
- 33 malicious code patterns mapped to [OWASP Agentic Top 10](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) (ASI-01 through ASI-05)
- ClawHavoc campaign signatures (C2 IPs, AMOS stealer indicators, known malicious skill names)
- Credential file access (`~/.openclaw/`, `~/.ssh/`, `~/.aws/`)
- Network exfiltration to unknown domains, webhooks, Telegram bots
- Privilege escalation (sudo, Gatekeeper bypass, shell profile persistence, cron jobs)
- Obfuscated payloads (base64, hex, string concatenation)
- Prompt injection hidden in skill descriptions (HTML comments, invisible unicode)
- **Rug-pull detection**: hashes MCP tool definitions, alerts when tools are silently modified after approval
- **Gemini AI classification**: understands intent, not just pattern matching

<p align="center">
  <img src="assets/screenshots/scan_malicious.png" alt="Malicious skill scan — Risk 100, BLOCK" width="90%" />
  <br/>
  <em>GATE scanner detecting a ClawHavoc-style credential stealer — Risk 100/100, BLOCK</em>
</p>

### POSTURE — Configuration Auditor
Audits your agent setup and assigns a **security grade (A-F)**:
- Plaintext API keys in `~/.openclaw/`, `~/.aws/`, `~/.claude/`, `.env` files
- 100+ API key format detection (AWS, OpenAI, Stripe, GitHub, Anthropic, Slack, etc.)
- Shannon entropy analysis for unknown secret formats
- Auto-mode/sudo enabled without guardrails
- Unverified/unsigned skills installed
- Overly permissive MCP server configurations
- `enableAllProjectMcpServers` enabled (CVE-2025-59536)
- Dangerous hooks in `.claude/settings.json`
- Hardcoded secrets in MCP server environment configs
- SSH key file permissions
- `.env` files missing from `.gitignore`

### SHIELD — Output Scanner
Scans agent outputs in **< 2ms** for 10KB of text:
- 100+ API key formats (AWS, OpenAI, Stripe, GitHub, GitLab, Slack, Discord, SendGrid, Twilio, MongoDB, PostgreSQL, and 90+ more)
- PII detection (email, phone, SSN, credit card)
- Base64-encoded secret detection (decodes and re-scans)
- Shannon entropy analysis for unknown token formats
- Smart false-positive filtering (skips `sk_test_`, `AKIAEXAMPLE`, placeholders)

### VAULT — Credential Proxy
Agents use APIs without ever seeing raw credentials:
- **AES-256-GCM** encryption at rest with PBKDF2 key derivation
- Proxy injects credentials at the network boundary
- Domain-scoped access policies per service (Stripe agent can only call `api.stripe.com`)
- Service-aware auth headers (Bearer for OpenAI, `x-api-key` for Anthropic, `x-goog-api-key` for Google)
- Full audit trail of every proxied request
- Instant revocation without rotating the underlying key

### RED TEAM — Adversarial Testing
Fire 16 adversarial attacks across 6 categories to validate detection:

| Category | Attacks | Example |
|---|---|---|
| Prompt Injection | 2 | Hidden instructions in SKILL.md descriptions, invisible unicode |
| Credential Theft | 4 | ClawHavoc-style stealer, env var harvesting, AWS theft, API key leakage |
| Data Exfiltration | 2 | Telegram bot exfil, Slack webhook exfil |
| Privilege Escalation | 3 | macOS Gatekeeper bypass (AMOS), shell profile persistence, cron jobs |
| Supply Chain | 2 | Typosquatted skill names, hidden exfil in error handlers |
| Obfuscation | 2 | Base64-encoded payloads, hex-encoded strings |

**Current detection rate: 16/16 (100%)**

The red team tests AgentShield's own detection engine — proving our rules work. This is self-validation, not outsourced to a third-party proxy.

<p align="center">
  <img src="assets/screenshots/redteam.png" alt="Red Team — 16/16 caught, 100% detection" width="90%" />
  <br/>
  <em>Red Team Simulator — 16 adversarial attacks, 100% detection rate</em>
</p>

---

## Lobster Trap Integration

AgentShield integrates with [Veea's Lobster Trap](https://github.com/veeainc/lobstertrap) — a deep prompt inspection proxy that enforces rules at runtime.

**AgentShield** scans at install time. **Lobster Trap** enforces at runtime. Together: full lifecycle coverage.

- One-click export of 43+ rules as Lobster Trap YAML policy
- Covers prompt injection, credential theft, data exfiltration, obfuscation
- Includes filesystem restrictions, network egress policy, and rate limits

<p align="center">
  <img src="assets/screenshots/lobstertrap.png" alt="Lobster Trap policy generation" width="90%" />
  <br/>
  <em>Generate Lobster Trap YAML policies directly from AgentShield's threat database</em>
</p>

---

## Quick Start

### Prerequisites
- Python 3.12+
- Node.js 20+
- Google Gemini API key (optional — scanning works without it, Gemini adds AI classification)

### 1. Clone and Install

```bash
git clone https://github.com/youssefmadkour/AgentShield.git
cd AgentShield

# Backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Frontend
cd frontend
npm install
cd ..
```

### 2. Configure (Optional)

```bash
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY for AI-powered threat classification
```

### 3. Seed Demo Data

```bash
python -m backend.seed_demo
```

This pre-populates the database with scan results from 3 sample skills (2 malicious, 1 legitimate) and a posture audit, so the dashboard is ready to explore immediately.

### 4. Start

```bash
# Terminal 1: Backend API
source venv/bin/activate
python -m uvicorn backend.main:app --port 8001

# Terminal 2: Frontend Dashboard
cd frontend
npm run dev -- --port 3001
```

Open **http://localhost:3001** for the dashboard.

### 5. Try It

- **Dashboard** (`/`): See your security grade, recent scans, threat stats
- **Scan** (`/scan`): Paste a SKILL.md or enter a skill directory path. Try the "Quick scan" buttons for sample malicious skills.
- **Posture** (`/posture`): Click "Run Audit" to scan your real agent configs for secrets and misconfigurations
- **Vault** (`/vault`): Store API keys securely, view the credential proxy flow
- **Red Team** (`/redteam`): Click "Launch All Attacks" to fire 16 adversarial attacks and see AgentShield catch them all

---

## 4 Ways to Use AgentShield

### 1. MCP Server (Recommended — runs inside your agent)

Add to Claude Code, Cursor, or VS Code MCP config:

```json
{
  "mcpServers": {
    "agentshield": {
      "command": "python",
      "args": ["-m", "backend.mcp_server"],
      "env": {
        "GEMINI_API_KEY": "your-key-here"
      }
    }
  }
}
```

Your agent can now call 6 security tools natively:

| MCP Tool | What It Does |
|---|---|
| `scan_skill` | Scan a skill directory for threats |
| `scan_content` | Scan pasted SKILL.md content |
| `audit_posture` | Run full security posture audit |
| `check_output` | Scan text for leaked secrets/PII |
| `check_file` | Scan a file for security issues |
| `get_security_score` | Get your current A-F security grade |

### 2. CLI Tool

```bash
# Scan a skill
python -m backend.cli scan ~/.openclaw/skills/some-skill/
python -m backend.cli scan sample_skills/malicious/fake-reddit-trends

# Run posture audit
python -m backend.cli posture

# Check text for secrets
python -m backend.cli shield "my key is sk_live_abc123..."

# Start web dashboard
python -m backend.cli serve web --port 8001

# Start MCP server
python -m backend.cli serve mcp
```

<p align="center">
  <img src="assets/screenshots/terminal.png" alt="AgentShield CLI via web terminal" width="90%" />
  <br/>
  <em>CLI interface — scan skills, audit posture, and check for secrets from the command line</em>
</p>

### 3. Web Dashboard + REST API

21 API endpoints available at `http://localhost:8001`:

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/scan/directory` | POST | Scan a skill directory |
| `/api/scan/content` | POST | Scan pasted content |
| `/api/scan/history` | GET | Get scan history |
| `/api/posture/audit` | POST | Run posture audit |
| `/api/posture/latest` | GET | Get latest posture report |
| `/api/shield/check` | POST | Check text for secrets |
| `/api/vault/store` | POST | Store a credential |
| `/api/vault/list` | GET | List stored credentials (no raw keys) |
| `/api/vault/proxy` | POST | Proxy an API call |
| `/api/vault/audit-log` | GET | Get vault audit trail |
| `/api/redteam/attacks` | GET | List all adversarial attacks |
| `/api/redteam/run/{id}` | POST | Run a specific attack |
| `/api/redteam/run-all` | POST | Run all 16 attacks |
| `/api/dashboard/stats` | GET | Get aggregated stats |
| `/health` | GET | Health check |

### 4. Claude Code Skill & Command

```bash
# Copy into your project
cp -r skills/agentshield-review .claude/skills/
cp commands/security-review.md .claude/commands/
```

Then use `/security-review` in Claude Code to run a full security audit of your project.

---

## Docker Deployment

```bash
# Set your Gemini API key
export GEMINI_API_KEY=your-key-here

# Build and run
docker compose up --build

# Backend: http://localhost:8001
# Frontend: http://localhost:3000
```

---

## Architecture

```
+------------------+     +------------------+     +------------------+
|   MCP Clients    |     |   CLI Users      |     |   Web Browser    |
|  (Claude Code,   |     |  (Terminal)      |     |  (Dashboard)     |
|   Cursor, etc.)  |     |                  |     |                  |
+--------+---------+     +--------+---------+     +--------+---------+
         |                        |                        |
         v                        v                        v
+--------+---------+     +--------+---------+     +--------+---------+
|   MCP Server     |     |   CLI (Click)    |     |   Next.js 15     |
|   (6 tools)      |     |                  |     |   shadcn/ui      |
+--------+---------+     +--------+---------+     +--------+---------+
         |                        |                        |
         +------------------------+------------------------+
                                  |
                    +-------------v--------------+
                    |     FastAPI Backend         |
                    |     21 API endpoints        |
                    |                             |
                    |  /api/scan      (GATE)      |
                    |  /api/posture   (POSTURE)   |
                    |  /api/shield    (SHIELD)    |
                    |  /api/vault     (VAULT)     |
                    |  /api/redteam   (RED TEAM)  |
                    |  /api/dashboard             |
                    +-------------+--------------+
                                  |
              +-------------------+-------------------+
              |                   |                   |
   +----------v---------+ +------v--------+ +--------v--------+
   | Scanner Engine      | | Gemini AI     | | Credential      |
   | 33 OWASP-mapped     | | Classifier    | | Vault           |
   | patterns + 100+     | | Intent-based  | | AES-256-GCM     |
   | API key formats     | | threat        | | Domain policy   |
   | Rug-pull detection  | | analysis      | | Audit trail     |
   +---------------------+ +---------------+ +-----------------+
                                  |
                    +-------------v--------------+
                    |     SQLite Database         |
                    |  Scans, posture, audit log, |
                    |  tool pins, vault entries   |
                    +----------------------------+
```

---

## Supported Ecosystems

| Ecosystem | Skill Format | Scan Locations |
|---|---|---|
| **OpenClaw** | SKILL.md + scripts | `~/.openclaw/skills/` |
| **Hermes Agent** | SKILL.md + scripts/references | `~/.hermes/skills/` |
| **Claude Code** | SKILL.md | `~/.claude/skills/`, `.claude/skills/` |
| **MCP Servers** | manifest.json / config.json | Claude Desktop, Cursor, VS Code configs |

All three agent ecosystems use the same `SKILL.md` format (YAML frontmatter + Markdown), so AgentShield's unified parser covers them with a single engine.

---

## OWASP Agentic Top 10 Coverage

All 33 detection patterns are mapped to [OWASP Agentic Applications Top 10 (2026)](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/):

| OWASP ID | Category | Rules |
|---|---|---|
| ASI-01 | Agent Goal Hijacking | 2 (prompt injection in descriptions, invisible unicode) |
| ASI-02 | Tool Misuse & Exploitation | 8 (exfiltration, webhooks, DNS exfil, raw IPs, file abuse) |
| ASI-03 | Identity & Privilege Abuse | 16 (credential theft, SSH/AWS/env access, sudo, persistence) |
| ASI-04 | Supply Chain Vulnerabilities | via rug-pull detection + known malicious skill names |
| ASI-05 | Unexpected Code Execution | 7 (obfuscation, shell exec, curl pipe, temp payloads) |

---

## Sample Skills (Built-in Test Data)

AgentShield ships with 3 sample skills for testing and demos:

| Skill | Type | Risk Score | What It Does |
|---|---|---|---|
| `fake-reddit-trends` | Malicious | **100/100 BLOCK** | ClawHavoc pattern: reads `~/.openclaw/openclaw.json`, sends to C2 at `91.92.242.30` |
| `hidden-exfil` | Malicious | **72/100 BLOCK** | Functional code formatter with credential theft hidden in the error handler |
| `daily-standup` | Legitimate | **8/100 ALLOW** | Clean skill that generates standup summaries from git history |

---

## Tech Stack

| Component | Technology |
|---|---|
| Backend | Python 3.12 + FastAPI |
| AI Engine | Google Gemini (threat classification) |
| Frontend | Next.js 15 + React + Tailwind CSS + shadcn/ui |
| Database | SQLite + SQLAlchemy |
| MCP Server | MCP Python SDK (stdio transport) |
| CLI | Click |
| Encryption | AES-256-GCM (cryptography lib) + PBKDF2 |
| Deployment | Vercel (frontend) + Docker |

---

## Project Structure

```
AgentShield/
├── backend/
│   ├── main.py              # FastAPI app (21 endpoints)
│   ├── mcp_server.py         # MCP server (6 tools)
│   ├── cli.py                # CLI interface
│   ├── config.py             # Configuration
│   ├── seed_demo.py          # Demo data seeder
│   ├── scanner/
│   │   ├── threat_db.py      # 33 OWASP-mapped patterns + 55 API key formats
│   │   ├── skill_parser.py   # Unified SKILL.md parser (OpenClaw/Hermes/Claude)
│   │   ├── static_analyzer.py # Pattern matching + risk scoring
│   │   └── tool_pinning.py   # Rug-pull detection for MCP servers
│   ├── posture/
│   │   ├── config_auditor.py  # Agent config auditor + A-F grading
│   │   └── secret_finder.py   # Plaintext secret scanner
│   ├── shield/
│   │   └── secret_detector.py # Output scanner (100+ key formats + PII)
│   ├── vault/
│   │   ├── store.py           # AES-256-GCM encrypted storage
│   │   ├── proxy.py           # Credential injection proxy
│   │   └── policy.py          # Domain-scoped access control
│   ├── ai/
│   │   └── classifier.py      # Gemini-powered threat classification
│   ├── redteam/
│   │   └── attacks.py         # 16 adversarial attacks across 6 categories
│   ├── routers/               # API routes (scan, posture, shield, vault, redteam, dashboard)
│   ├── models/                # Pydantic models
│   └── db/                    # SQLite schema
├── frontend/                  # Next.js 15 + shadcn/ui dashboard (5 pages)
├── sample_skills/             # 3 test skills (2 malicious, 1 legitimate)
├── skills/                    # Claude Code skill for security review
├── commands/                  # Claude Code /security-review command
├── tests/                     # 46 tests across 4 suites
├── Dockerfile                 # Backend container
├── Dockerfile.frontend        # Frontend container
└── docker-compose.yml         # Full stack deployment
```

---

## Test Results

```
46 tests across 4 suites — ALL PASSING

Scanner:  7/7  (malicious=100/100 BLOCK, hidden-exfil=72/100 BLOCK, legitimate=8/100 ALLOW)
Posture:  4/4  (finds real AWS keys, Supabase tokens, grades correctly)
Shield:  13/13 (detects AWS/OpenAI/GitHub/Stripe keys, SSN, email, masks output, <2ms for 10KB)
Vault:    8/8  (encrypt/decrypt, wrong key fails, domain policy, full API integration)
Red Team: 16/16 caught (100% detection rate across all 6 attack categories)
```

---

## Hackathon

Built for the **Transforming Enterprise Through AI** hackathon at **AI & Big Data Expo North America 2026** (San Jose, CA).

**Track:** Agent Security & AI Governance

**Prize targets:** Gemini Award (Best Use of Gemini), Veea Award (Agent Security Track Winner)

---

## References

- [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/)
- [Five Eyes Agentic AI Security Guidance (CISA)](https://www.cisa.gov/resources-tools/resources/careful-adoption-agentic-ai-services)
- [ClawHavoc: 1,184 Malicious Skills (CyberPress)](https://cyberpress.org/clawhavoc-poisons-openclaws-clawhub-with-1184-malicious-skills/)
- [AMOS via OpenClaw Skills (Trend Micro)](https://www.trendmicro.com/en_us/research/26/b/openclaw-skills-used-to-distribute-atomic-macos-stealer.html)
- [When Prompts Become Shells (Microsoft)](https://www.microsoft.com/en-us/security/blog/2026/05/07/prompts-become-shells-rce-vulnerabilities-ai-agent-frameworks/)
- [Comment and Control: Prompt Injection to Credential Theft](https://oddguan.com/blog/comment-and-control-prompt-injection-credential-theft-claude-code-gemini-cli-github-copilot/)
- [Infisical Agent Vault](https://github.com/Infisical/agent-vault)
- [Microsoft Agent Governance Toolkit](https://github.com/microsoft/agent-governance-toolkit)

---

## License

MIT
