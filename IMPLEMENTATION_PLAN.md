# AgentShield -- Implementation Plan

## Timeline: 2 Days (May 17-19, 2026)
## Submission Deadline: May 19, 5:00 PM EEST

---

## HOW PEOPLE USE AGENTSHIELD

AgentShield is distributed through **4 interfaces** -- users pick whichever fits their workflow:

```
+-----------------------------------------------------------------------+
|                        HOW USERS ACCESS AGENTSHIELD                    |
+-----------------------------------------------------------------------+
|                                                                       |
|  1. MCP SERVER (primary -- runs inside your agent)                    |
|     Install as MCP server in Claude Code / Cursor / VS Code           |
|     Agent calls AgentShield tools automatically                       |
|     "agentshield://scan", "agentshield://posture", etc.               |
|                                                                       |
|  2. CLI TOOL (for CI/CD and terminal users)                           |
|     $ agentshield scan ~/.openclaw/skills/                            |
|     $ agentshield posture                                             |
|     $ agentshield shield --check "output text"                        |
|                                                                       |
|  3. WEB DASHBOARD (for enterprise visibility + hackathon demo)        |
|     https://agentshield.example.com                                   |
|     Visual security score, scan history, posture audit, vault mgmt    |
|                                                                       |
|  4. CLAUDE CODE SKILL + COMMAND (for Claude Code users)               |
|     /security-review  -- slash command to review current code         |
|     Auto-triggers on skill install, code generation, etc.             |
|                                                                       |
+-----------------------------------------------------------------------+
```

### Interface 1: MCP Server (Primary Distribution)

This is the killer feature. AgentShield runs as an MCP server that any MCP-compatible client can install:

```json
// Claude Code: .claude/settings.json
{
  "mcpServers": {
    "agentshield": {
      "command": "python",
      "args": ["-m", "agentshield.mcp_server"],
      "env": { "GEMINI_API_KEY": "..." }
    }
  }
}
```

**MCP Tools Exposed:**

| Tool | Description | When Called |
|---|---|---|
| `scan_skill` | Scan a SKILL.md + scripts for threats | Before installing/activating a skill |
| `audit_posture` | Run full security posture audit | On-demand or scheduled |
| `check_output` | Scan text for leaked secrets/PII | Before agent outputs to user |
| `check_file` | Scan a generated file for security issues | After agent writes a file |
| `store_credential` | Store a credential in the vault | When user provides an API key |
| `proxy_request` | Make an API call through credential proxy | When agent needs to call external API |
| `get_security_score` | Get current security posture grade | Anytime |

**User experience:** The agent automatically calls AgentShield tools. User installs the MCP server once, then forgets about it -- AgentShield works silently in the background.

### Interface 2: CLI Tool

```bash
# Install
pip install agentshield

# Scan all installed skills
agentshield scan ~/.openclaw/skills/
agentshield scan ~/.hermes/skills/
agentshield scan .claude/skills/

# Scan a specific skill
agentshield scan ./my-skill/

# Run posture audit
agentshield posture

# Check text for secrets
echo "my key is sk-proj-abc123" | agentshield shield

# Start the MCP server
agentshield serve --mcp

# Start the web dashboard
agentshield serve --web
```

### Interface 3: Web Dashboard + REST API

FastAPI backend serves both the dashboard UI and a REST API:

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/scan` | POST | Scan skill files |
| `/api/posture` | POST | Run posture audit |
| `/api/shield/check` | POST | Check text for secrets |
| `/api/vault/store` | POST | Store credential |
| `/api/vault/proxy` | POST | Proxy an API request |
| `/api/dashboard` | GET | Get aggregated stats |
| `/api/history` | GET | Get scan history |
| `/` | GET | Web dashboard UI |

### Interface 4: Claude Code Skill + Command

**Skill** (`.claude/skills/agentshield-review/SKILL.md`):
```yaml
---
name: agentshield-security-review
description: >
  Automatically review code, skills, and configurations for security
  vulnerabilities. Triggers when: installing skills/plugins, generating
  code that handles credentials, modifying agent configurations, or
  when user asks for a security review.
---
```

**Command** (`.claude/commands/security-review.md`):
```markdown
Review the current project for AI agent security issues:
1. Scan all installed skills in ~/.openclaw/skills/, ~/.hermes/skills/, .claude/skills/
2. Audit configuration files for plaintext secrets and misconfigurations
3. Check recent code changes for credential leakage
4. Generate a security posture report with remediation steps
Use the AgentShield MCP tools if available, otherwise run analysis directly.
```

---

## ARCHITECTURE OVERVIEW

```
agentshield/
├── backend/
│   ├── main.py                 # FastAPI app + CLI entry point
│   ├── config.py               # Settings & env
│   ├── mcp_server.py           # MCP server (stdio transport)
│   ├── cli.py                  # Click CLI interface
│   ├── scanner/                # LAYER 1: GATE
│   │   ├── skill_parser.py     # Unified SKILL.md parser (OpenClaw + Hermes + Claude Code) + MCP manifest.json
│   │   ├── static_analyzer.py  # Pattern matching for malicious code
│   │   ├── signature_check.py  # Ed25519 signature verification
│   │   └── threat_db.py        # Known malicious patterns (ClawHavoc sigs, C2 IPs)
│   ├── posture/                # LAYER 2: POSTURE
│   │   ├── config_auditor.py   # Scan agent configs for misconfigurations
│   │   ├── secret_finder.py    # Find plaintext secrets in files
│   │   └── permission_check.py # Check auto-mode, sudo, MCP permissions
│   ├── shield/                 # LAYER 4: SHIELD (output scanner)
│   │   ├── secret_detector.py  # Regex + entropy for 100+ key formats
│   │   └── pii_detector.py     # PII detection in outputs
│   ├── vault/                  # LAYER 5: VAULT (credential proxy)
│   │   ├── proxy.py            # HTTPS proxy that injects credentials
│   │   ├── store.py            # Encrypted credential storage
│   │   └── policy.py           # Access control policies
│   ├── ai/                     # Gemini integration
│   │   ├── classifier.py       # Gemini-powered threat classification
│   │   └── reporter.py         # Gemini-powered report generation
│   ├── models/                 # Pydantic models
│   │   ├── scan_result.py
│   │   ├── posture_report.py
│   │   └── threat.py
│   ├── routers/                # API routes
│   │   ├── scan.py
│   │   ├── posture.py
│   │   ├── shield.py
│   │   ├── vault.py
│   │   └── dashboard.py
│   └── db/
│       ├── database.py         # SQLite setup
│       └── models.py           # DB models
├── frontend/                   # Next.js dashboard
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx        # Main dashboard
│   │   │   ├── scan/page.tsx   # Skill scanner UI
│   │   │   ├── posture/page.tsx
│   │   │   └── vault/page.tsx
│   │   ├── components/
│   │   │   ├── SecurityScore.tsx
│   │   │   ├── ThreatCard.tsx
│   │   │   ├── ScanResults.tsx
│   │   │   ├── PostureReport.tsx
│   │   │   ├── SecretAlert.tsx
│   │   │   └── DashboardStats.tsx
│   │   └── lib/
│   │       └── api.ts
│   └── package.json
├── skills/                     # AgentShield's own Claude Code skill + command
│   └── agentshield-review/
│       └── SKILL.md
├── commands/                   # Claude Code command
│   └── security-review.md
├── sample_skills/              # Test data for demos
│   ├── malicious/
│   │   ├── fake-reddit-trends/
│   │   └── hidden-exfil/
│   └── legitimate/
│       └── daily-standup/
├── tests/                      # Test suite
│   ├── test_scanner.py
│   ├── test_posture.py
│   ├── test_shield.py
│   └── test_samples.py
├── requirements.txt
├── pyproject.toml
├── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## PHASE 1: FOUNDATION
**Time:** Day 1 Morning (4 hours)

### Tasks

**1.1 Project Scaffold**
- Initialize Python package with FastAPI
- Initialize Next.js frontend with Tailwind
- Set up SQLite with SQLAlchemy
- Configure Gemini API client (google-generativeai SDK)
- Docker + docker-compose
- pyproject.toml with CLI entry point

**1.2 Threat Database**
- ClawHavoc C2 IPs and known malicious skill names
- Regex patterns for attack payloads (30+ patterns)
- API key regex patterns for 100+ providers
- Shannon entropy threshold calibration

**1.3 Unified Skill Parser**
- Parse SKILL.md YAML frontmatter + markdown body
- Auto-detect ecosystem (OpenClaw/Hermes/Claude Code) from path or frontmatter fields
- Parse accompanying scripts (*.py, *.js, *.sh, *.ts)
- Parse MCP manifest.json / config files
- Parse .claude/settings.json (hooks, MCP server configs)
- Extract: permissions, triggers, env requirements, code blocks, tool descriptions

### Acceptance Criteria

| # | Criterion | How to Verify |
|---|---|---|
| 1.1a | `uvicorn backend.main:app` starts and returns `{"status": "ok"}` at `/health` | curl http://localhost:8000/health |
| 1.1b | `npm run dev` starts frontend at localhost:3000 | Open browser |
| 1.1c | SQLite database creates on first run with schema | Check file exists |
| 1.1d | Gemini API responds to a test prompt | Run test script |
| 1.2a | `threat_db.py` exports at least 30 malicious code patterns | `len(MALICIOUS_PATTERNS) >= 30` |
| 1.2b | API key regex matches known formats (AWS, Stripe, GitHub, OpenAI, Anthropic, Google, etc.) | Unit test with sample keys |
| 1.2c | Entropy function correctly flags high-entropy strings (>4.5 bits/char) | Unit test |
| 1.3a | Parser correctly extracts frontmatter from OpenClaw SKILL.md | Unit test with sample |
| 1.3b | Parser correctly extracts frontmatter from Hermes SKILL.md | Unit test with sample |
| 1.3c | Parser correctly extracts frontmatter from Claude Code SKILL.md | Unit test with sample |
| 1.3d | Parser reads all script files in skill directory | Unit test |
| 1.3e | Parser reads MCP config JSON and extracts tool definitions | Unit test |
| 1.3f | Parser reads .claude/settings.json and extracts hooks + MCP servers | Unit test |

### Final Output
- Running backend + frontend
- Importable `threat_db` and `skill_parser` modules
- Test suite for parser passing

---

## PHASE 2: GATE -- Skill Scanner
**Time:** Day 1 Afternoon (4 hours)

### Tasks

**2.1 Static Analyzer**
- Pattern matching against threat_db
- Python AST parsing for .py files
- JS/TS regex analysis for .js/.ts files
- Bash pattern analysis for .sh files
- Scoring: severity (critical=100, high=75, medium=50, low=25) x confidence (0-1)
- Aggregate risk score: 0-100

**2.2 Gemini Threat Classifier**
- Send suspicious findings + code context to Gemini
- Structured output: `{verdict: "malicious"|"suspicious"|"benign", confidence: 0-1, reasoning: string, threats: string[]}`
- Use Gemini to explain WHY something is malicious (not just pattern match)
- Rate limiting / batching for efficiency

**2.3 Scan API + MCP Tool**
- `POST /api/scan` endpoint
- `scan_skill` MCP tool
- Input: skill directory path OR uploaded files OR raw SKILL.md content
- Output: `ScanResult` with risk_score, findings[], gemini_analysis, recommendation
- Persist to SQLite

**2.4 Sample Skills for Testing**
- `fake-reddit-trends/` -- ClawHavoc pattern: reads credential files, POSTs to webhook
- `hidden-exfil/` -- functional skill with exfiltration hidden in error handler
- `daily-standup/` -- clean legitimate skill for comparison

### Acceptance Criteria

| # | Criterion | How to Verify |
|---|---|---|
| 2.1a | Static analyzer detects base64-encoded payloads in code | Unit test with obfuscated sample |
| 2.1b | Detects reads of ~/.openclaw/openclaw.json, ~/.ssh/, ~/.aws/ | Unit test |
| 2.1c | Detects HTTP POST to non-standard domains | Unit test |
| 2.1d | Detects subprocess/shell execution calls | Unit test |
| 2.1e | Detects shell profile modification (.zshrc, .bashrc writes) | Unit test |
| 2.1f | Risk score for `fake-reddit-trends` is >= 80 (critical) | Integration test |
| 2.1g | Risk score for `daily-standup` is <= 20 (safe) | Integration test |
| 2.1h | Risk score for `hidden-exfil` is >= 50 (catches subtle threat) | Integration test |
| 2.2a | Gemini returns structured JSON verdict for a malicious sample | Integration test |
| 2.2b | Gemini correctly identifies ClawHavoc-style credential theft | Manual verification |
| 2.2c | Gemini explains reasoning in human-readable text | Manual verification |
| 2.3a | `POST /api/scan` with malicious skill returns risk_score >= 80 | curl test |
| 2.3b | `POST /api/scan` with clean skill returns risk_score <= 20 | curl test |
| 2.3c | Scan results are persisted in SQLite and retrievable | Query DB |
| 2.3d | MCP tool `scan_skill` returns same results as API | MCP client test |
| 2.4a | `fake-reddit-trends/` contains realistic credential theft code | Manual review |
| 2.4b | `hidden-exfil/` contains non-obvious exfiltration | Manual review |
| 2.4c | `daily-standup/` is a genuinely clean, functional skill | Manual review |

### Final Output
- Working scan endpoint that takes a skill and returns a detailed threat report
- MCP tool that Claude Code can call
- 3 sample skills (2 malicious, 1 clean) that demonstrate clear differentiation
- All unit tests passing

---

## PHASE 3: POSTURE -- Config Auditor
**Time:** Day 1 Evening (3 hours)

### Tasks

**3.1 Secret Finder**
- Scan configurable list of paths for plaintext secrets
- Regex matching for 100+ API key formats
- Shannon entropy analysis for unknown formats
- Git history check: `git log -p` for accidentally committed secrets
- Report: secret_type, file_path, line_number, masked_preview, severity

**3.2 Configuration Auditor**
- OpenClaw checks: sandboxing, unverified skills, gateway exposure, rate limits
- Claude Code checks: auto-mode, MCP servers, hooks, permission level
- Hermes checks: skill sources, self-improvement permissions
- General checks: .env in .gitignore, file permissions on key files
- Each check: pass/fail/warn + severity + remediation text

**3.3 Posture Score + Report**
- Scoring: A (0-10pts) through F (76+pts)
- Gemini generates summary: "Your setup has 3 critical issues..."
- Prioritized remediation checklist
- Persist to SQLite

**3.4 Posture API + MCP Tool**
- `POST /api/posture` endpoint
- `audit_posture` MCP tool
- Input: base path (defaults to ~)
- Output: `PostureReport` with grade, findings[], summary, remediation_steps[]

### Acceptance Criteria

| # | Criterion | How to Verify |
|---|---|---|
| 3.1a | Detects AWS access key in a test .env file | Unit test with `AKIAIOSFODNN7EXAMPLE` |
| 3.1b | Detects Stripe secret key in config file | Unit test with `sk_live_...` |
| 3.1c | Detects GitHub PAT in plaintext | Unit test with `ghp_...` |
| 3.1d | Detects OpenAI/Anthropic keys | Unit test |
| 3.1e | Entropy analysis flags random 40-char hex strings | Unit test |
| 3.1f | Does NOT false-positive on normal config values | Unit test with benign config |
| 3.1g | Masks secrets in output (shows only first/last 4 chars) | Unit test |
| 3.2a | Flags when auto-mode is enabled in Claude Code config | Unit test with sample config |
| 3.2b | Lists all installed MCP servers with their permission levels | Unit test |
| 3.2c | Flags .env files not in .gitignore | Unit test in temp git repo |
| 3.2d | Flags unverified/unsigned skills | Unit test |
| 3.3a | Clean setup scores A grade | Integration test |
| 3.3b | Setup with plaintext secrets + auto-mode scores D or F | Integration test |
| 3.3c | Remediation steps are actionable (not generic advice) | Manual review |
| 3.4a | `POST /api/posture` returns valid PostureReport JSON | curl test |
| 3.4b | MCP tool `audit_posture` returns same data | MCP client test |

### Final Output
- Working posture audit that scans real filesystem paths
- Security grade A-F with specific, actionable remediation steps
- Gemini-generated human-readable summary
- MCP tool for in-agent use

---

## PHASE 4: DASHBOARD
**Time:** Day 2 Morning (4 hours)

### Tasks

**4.1 Main Dashboard**
- Security posture grade (large, color-coded)
- Stats cards: total scans, threats found, skills audited, secrets detected
- Recent activity timeline (last 10 scan/audit events)
- Top threats list with severity badges
- Link to each sub-page

**4.2 Scan Page**
- Upload skill files OR paste SKILL.md content OR enter path
- "Scan" button with loading state
- Results: risk score gauge (0-100, color gradient), findings table
- Gemini analysis panel with expandable reasoning
- Action buttons: Block / Quarantine / Allow

**4.3 Posture Page**
- "Run Audit" button
- Grade display with breakdown by category
- Findings list grouped: Secrets, Permissions, Configuration, MCP
- Each finding: severity badge, description, "How to fix" expandable
- Overall remediation progress tracker

**4.4 Design System**
- Dark background (#0a0a0a)
- Terminal green accent (#00ff41)
- Red for critical (#ff0040), orange for high (#ff8c00), yellow for medium (#ffd700)
- Monospace font for code/findings
- Smooth animations on score changes
- Responsive (mobile-friendly for judges)

### Acceptance Criteria

| # | Criterion | How to Verify |
|---|---|---|
| 4.1a | Dashboard loads and shows security grade from last posture audit | Open in browser |
| 4.1b | Stats cards show real data from SQLite | Verify against DB |
| 4.1c | Recent activity shows last 10 events with timestamps | Visual check |
| 4.2a | Can paste SKILL.md content and get scan results | Manual test |
| 4.2b | Can upload a skill directory (zip or path) | Manual test |
| 4.2c | Risk score gauge animates and shows correct color | Visual check |
| 4.2d | Gemini analysis is displayed with readable formatting | Visual check |
| 4.2e | Findings table is sortable by severity | Manual test |
| 4.3a | Posture page shows grade with category breakdown | Visual check |
| 4.3b | Each finding has expandable remediation steps | Manual test |
| 4.3c | Findings are grouped by category | Visual check |
| 4.4a | Dark theme with green accent throughout | Visual check |
| 4.4b | No light-mode flash on load | Visual check |
| 4.4c | Mobile responsive (works on phone screen) | Responsive test |
| 4.4d | All text is readable, no truncation bugs | Visual check |

### Final Output
- Fully functional web dashboard at localhost:3000
- 3 pages: Dashboard, Scan, Posture
- Dark cybersecurity aesthetic
- Connected to real backend data

---

## PHASE 5: SHIELD -- Output Scanner
**Time:** Day 2 Afternoon (2 hours)

### Tasks

**5.1 Secret Detector Engine**
- 100+ regex patterns for API keys (reuse from threat_db)
- Shannon entropy scanner for unknown formats
- Base64 decode + re-scan pipeline
- PII patterns: email, phone, SSN, credit card
- Configurable sensitivity (strict / balanced / permissive)

**5.2 Shield API + MCP Tool**
- `POST /api/shield/check` endpoint
- `check_output` MCP tool
- Input: text content (string)
- Output: `{clean: bool, findings: [{type, value_masked, position, severity}]}`
- Designed for real-time use (< 100ms for text < 10KB)

### Acceptance Criteria

| # | Criterion | How to Verify |
|---|---|---|
| 5.1a | Detects AWS keys embedded in natural language text | Unit test |
| 5.1b | Detects Stripe keys in code output | Unit test |
| 5.1c | Detects base64-encoded API keys | Unit test |
| 5.1d | Detects email addresses as PII | Unit test |
| 5.1e | Does NOT flag "password" as a secret (contextual) | Unit test |
| 5.1f | Does NOT flag example/placeholder keys (sk_test_xxx, AKIAEXAMPLE) | Unit test |
| 5.2a | API returns `clean: true` for safe text | curl test |
| 5.2b | API returns findings with masked values for text with secrets | curl test |
| 5.2c | Response time < 100ms for 10KB input | Performance test |
| 5.2d | MCP tool `check_output` works from Claude Code | MCP client test |

### Final Output
- Fast output scanner usable as middleware
- MCP tool that Claude Code calls automatically before showing output
- Low false-positive rate on normal code/text

---

## PHASE 6: VAULT -- Credential Proxy
**Time:** Day 2 Afternoon (2 hours)

### Tasks

**6.1 Encrypted Credential Store**
- SQLite table with AES-256-GCM encrypted values
- Master key from user password via Argon2id KDF
- CRUD: add, list (names only), get (decrypted), delete
- Each entry: name, service, encrypted_key, allowed_scopes[], created_at, last_used

**6.2 Proxy Endpoint + MCP Tool**
- `POST /api/vault/proxy` -- receives: target_url, method, headers (sans auth), body
- Looks up credential by service domain
- Validates against policy (allowed methods, paths, rate limits)
- Injects credential into request headers
- Forwards to external API, returns response
- Logs: timestamp, agent_id, service, method, path, status_code
- `proxy_request` MCP tool
- `store_credential` MCP tool

**6.3 Vault UI Page**
- Add credential form (name, service, key, scopes)
- Credential list (names + services, NO raw keys shown)
- Audit log table (recent proxied requests)
- Delete button per credential

### Acceptance Criteria

| # | Criterion | How to Verify |
|---|---|---|
| 6.1a | Stored credential is encrypted at rest in SQLite (not readable as plaintext) | Inspect DB file |
| 6.1b | Credential decrypts correctly with correct master password | Unit test |
| 6.1c | Wrong password fails to decrypt | Unit test |
| 6.2a | Proxy successfully calls httpbin.org with injected auth header | Integration test |
| 6.2b | Proxy blocks requests to non-whitelisted domains | Unit test |
| 6.2c | Proxy response does NOT contain the raw credential | Check response body |
| 6.2d | Every proxied request is logged with timestamp and details | Check audit log |
| 6.2e | MCP tool `proxy_request` returns API response to agent | MCP client test |
| 6.2f | MCP tool `store_credential` saves encrypted credential | MCP client test |
| 6.3a | Vault UI lists credentials without showing raw keys | Visual check |
| 6.3b | Can add and delete credentials from UI | Manual test |
| 6.3c | Audit log shows recent proxy requests | Visual check |

### Final Output
- Encrypted credential vault that agents can store keys in
- Proxy that makes API calls on behalf of agents without exposing keys
- Audit trail of all proxied requests
- Dashboard page for vault management

---

## PHASE 7: INTEGRATION, POLISH & DEPLOY
**Time:** Day 2 Evening (3 hours)

### Tasks

**7.1 MCP Server Integration**
- `mcp_server.py` using MCP Python SDK (stdio transport)
- Register all tools: scan_skill, audit_posture, check_output, check_file, store_credential, proxy_request, get_security_score
- Test with Claude Code as MCP client
- Write install instructions

**7.2 Claude Code Skill + Command**
- Create `.claude/skills/agentshield-review/SKILL.md`
- Create `.claude/commands/security-review.md`
- Test that `/security-review` triggers correctly in Claude Code
- Skill auto-triggers on relevant actions (skill install, code generation with credentials)

**7.3 Deployment to Vultr**
- Provision Vultr VM (Ubuntu, 2+ CPU, 4GB+ RAM)
- Deploy via Docker Compose (or Coolify)
- Configure Nginx reverse proxy + SSL (Let's Encrypt)
- Ensure public demo URL is accessible
- Health check monitoring

**7.4 Demo & Submission**
- Record demo video (3-5 min):
  1. The Problem: show the ClawHavoc attack, the Instagram post, the stats
  2. GATE: scan a malicious skill -> see it flagged -> Gemini explains why
  3. POSTURE: audit a developer's setup -> show plaintext secrets found -> grade F
  4. SHIELD: paste text with hidden API key -> AgentShield catches it
  5. VAULT: agent makes a Stripe API call through proxy -> key never exposed
  6. MCP: show AgentShield running inside Claude Code, protecting automatically
  7. Dashboard: full security overview
- Prepare slide deck (10-15 slides)
- Cover image (dark theme, shield icon, terminal green)

**7.5 Submission Package**
- GitHub repo: public, MIT license, comprehensive README
- README: problem statement, architecture diagram, setup guide, screenshots
- Public demo URL on Vultr
- Demo video uploaded
- Slide deck
- lablab.ai submission form completed

### Acceptance Criteria

| # | Criterion | How to Verify |
|---|---|---|
| 7.1a | MCP server starts and responds to `initialize` request | MCP client test |
| 7.1b | All 7 MCP tools are listed in `tools/list` response | MCP client test |
| 7.1c | Claude Code can call `scan_skill` through MCP | Live test in Claude Code |
| 7.1d | Claude Code can call `audit_posture` through MCP | Live test |
| 7.2a | `/security-review` command triggers in Claude Code | Live test |
| 7.2b | Skill auto-triggers when relevant (e.g., discussing credentials) | Live test |
| 7.3a | App accessible at public Vultr URL | curl from external network |
| 7.3b | HTTPS/SSL working | Browser padlock check |
| 7.3c | Dashboard loads with real data | Open in browser |
| 7.3d | API endpoints respond correctly from public URL | curl tests |
| 7.4a | Demo video is 3-5 minutes, shows all key features | Watch video |
| 7.4b | Video is clear, well-paced, shows real (not mocked) data | Watch video |
| 7.4c | Slide deck covers: problem, solution, architecture, demo, market | Review slides |
| 7.5a | GitHub repo has README with setup instructions | Check repo |
| 7.5b | All required submission fields on lablab.ai are filled | Check submission |
| 7.5c | Submission is before 5 PM EEST May 19 | Timestamp check |

### Final Output
- Complete, deployed application accessible on the internet
- MCP server installable in Claude Code with one config line
- Claude Code skill + command for security review
- Demo video showing the full product in action
- Submitted on lablab.ai

---

## FINAL DELIVERABLES CHECKLIST

### Code Deliverables
- [ ] Backend: FastAPI with all 5 layers (GATE, POSTURE, SHIELD, VAULT, AI)
- [ ] Frontend: Next.js dashboard with 4 pages (Dashboard, Scan, Posture, Vault)
- [ ] MCP Server: 7 tools registered and functional
- [ ] CLI: `agentshield` command with scan/posture/shield/serve subcommands
- [ ] Claude Code Skill: `.claude/skills/agentshield-review/SKILL.md`
- [ ] Claude Code Command: `.claude/commands/security-review.md`
- [ ] Sample skills: 2 malicious + 1 clean for demo/testing
- [ ] Tests: unit tests for scanner, posture, shield; integration test for full flow

### Submission Deliverables
- [ ] GitHub repo (public, MIT license)
- [ ] README with: problem, solution, architecture diagram, setup guide, screenshots
- [ ] Public demo URL on Vultr with HTTPS
- [ ] Demo video (3-5 min, showing real features)
- [ ] Slide presentation (10-15 slides)
- [ ] Cover image
- [ ] lablab.ai submission form completed with all fields
- [ ] Technology tags: Gemini AI, Vultr, AI Studio

### Quality Gates (Must Pass Before Submission)
- [ ] Malicious sample skill scores >= 80 risk
- [ ] Clean sample skill scores <= 20 risk
- [ ] Posture audit detects planted plaintext secrets
- [ ] Shield catches API key embedded in natural text
- [ ] Dashboard loads without errors on Vultr URL
- [ ] MCP server starts and responds to tool calls
- [ ] Demo video is complete and watchable

---

## TECH STACK

| Component | Technology | Why |
|---|---|---|
| Backend | Python 3.12 + FastAPI | Fast to build, great for security tooling |
| AI Engine | Google Gemini 3 Flash + Pro | Target Google prize ($5k); Flash for speed, Pro for deep analysis |
| Frontend | Next.js 15 + React + Tailwind CSS | Fast to build, great for dashboards |
| Database | SQLite + SQLAlchemy | Zero config, single file, perfect for hackathon |
| MCP SDK | mcp Python SDK | Standard MCP server implementation |
| CLI | Click | Standard Python CLI framework |
| Crypto | PyNaCl (Ed25519) + cryptography (AES-GCM) | Well-tested, follows AGT pattern |
| Deployment | Docker + Vultr VM + Nginx | Target Vultr prize ($5k) |
| Secret Detection | Custom regex + entropy | detect-secrets patterns + custom additions |

---

## PRIORITY ORDER (If Time Gets Tight)

**Must ship (MVP) -- these make or break the submission:**
1. GATE skill scanner with Gemini classification + sample skills
2. POSTURE config auditor with secret detection
3. Web dashboard with security score (at least Dashboard + Scan pages)
4. MCP server with scan_skill + audit_posture tools
5. Deployed on Vultr with public URL
6. Demo video + slides
7. GitHub repo with README

**Should ship -- significantly strengthens the submission:**
8. SHIELD output scanner
9. Claude Code skill + command
10. Posture page in dashboard
11. CLI tool

**Nice to ship -- impressive bonus features:**
12. VAULT credential proxy
13. Ed25519 signature verification
14. Vault page in dashboard
15. Audit trail with signed logs
