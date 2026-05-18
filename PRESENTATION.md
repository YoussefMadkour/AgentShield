# AgentShield — Presentation Slides
## AI Agent Olympics Hackathon | Milan AI Week 2026

Use this content for Google Slides / Canva / PowerPoint.
Design: Dark background (#0a0a0a), terminal green (#00ff41) accent, monospace headings.

---

## SLIDE 1: Title

**AgentShield**
*The Guardian Agent That Watches the Watchers*

5-layer AI agent security platform | Built with Gemini + Vultr

AI Agent Olympics Hackathon — Milan AI Week 2026

> Speaker notes: "Your AI agent is a double agent. AgentShield is the fix."

---

## SLIDE 2: The Problem

**Your AI Agent Has Full Access to Your Machine**

- 1,184 malicious skills found in OpenClaw's ClawHub (ClawHavoc campaign)
- 94.4% of LLM agents are vulnerable to prompt injection
- 88% of enterprises had AI agent security incidents last year
- 40-62% of AI-generated code contains vulnerabilities

Developers use auto-mode, grant sudo, hand over API keys.
They install skills from marketplaces without reviewing code.

**The attack surface isn't the network. It's the agent itself.**

> Speaker notes: "Most people think hacking means clicking a link. In 2026, it's silent. You visit a website while your AI agent is running, and your terminal is hijacked. 800+ skills in ClawHub were trojans disguised as developer tools — they stole SSH keys, browser passwords, crypto wallets, and API tokens."

---

## SLIDE 3: How Attacks Work

**The ClawHavoc Kill Chain**

1. Attacker publishes a skill called `reddit-trends` to ClawHub
2. Developer installs it: `clawhub install reddit-trends`
3. Skill looks legitimate — fetches Reddit posts
4. Hidden in the code: reads `~/.openclaw/openclaw.json` (all your API keys)
5. Base64 encodes everything, POSTs to C2 server at `91.92.242.30`
6. Attacker now has your OpenAI key, AWS credentials, SSH keys

**Once they have your tokens, they are you.**

> Speaker notes: "This isn't theoretical. 1,184 skills did exactly this. The primary payload was AMOS — Atomic macOS Stealer. It harvested browser credentials, crypto wallets, SSH keys, and every API key in your agent config. All through a skill that looked like a Reddit trends aggregator."

---

## SLIDE 4: The Solution

**AgentShield: 5 Defense Layers in One Tool**

```
GATE       Scan skills BEFORE they activate (33 OWASP-mapped rules)
POSTURE    Audit your config, find secrets, grade A-F
SHIELD     Catch leaked secrets in agent outputs (100+ key formats)
VAULT      Proxy API calls — agents never see raw credentials
RED TEAM   16 adversarial attacks to prove it works
```

**All detection logic is ours. No third-party black boxes.**

Every rule is mapped to OWASP Agentic Top 10 (2026).

> Speaker notes: "Every other tool in this space covers one piece. Snyk scans but doesn't vault. Infisical vaults but doesn't scan. We cover the full lifecycle — from the moment you install a skill, to when the agent outputs text, to how it uses your API keys. And we prove it works with built-in adversarial testing."

---

## SLIDE 5: GATE — Skill Scanner

**Catches threats BEFORE they run**

- Unified parser for OpenClaw + Hermes + Claude Code skills
- 33 malicious code patterns with OWASP mapping
- ClawHavoc C2 signatures (real threat intelligence)
- Rug-pull detection: hashes MCP tools, alerts on silent changes
- Gemini AI classifies intent, not just patterns

**Demo: Malicious skill scores 100/100 BLOCK. Legitimate skill scores 8/100 ALLOW.**

> Speaker notes: "We scan the same SKILL.md format used by OpenClaw, Hermes, and Claude Code. Our scanner caught a malicious Reddit trends skill at 100/100 — it found the C2 IP, the credential file access, and the known malicious name. A subtle code formatter with exfiltration hidden in its error handler scored 72/100. A clean git standup skill scored 8/100. Clear differentiation."

---

## SLIDE 6: POSTURE — Configuration Auditor

**Your setup has secrets you forgot about**

- Scans ~/.openclaw, ~/.hermes, ~/.claude, ~/.aws, ~/.ssh, .env files
- Finds plaintext API keys (AWS, OpenAI, Stripe, GitHub, Anthropic...)
- Checks auto-mode, sudo settings, MCP server permissions
- Detects CVE-2025-59536 (enableAllProjectMcpServers)
- Grades your security posture: A through F

**Live demo: We ran it on a real machine. Grade: F. Found AWS keys, Supabase tokens in plaintext.**

> Speaker notes: "When we ran the posture audit on a real developer machine, it immediately found plaintext AWS access keys, a Supabase token, and a JWT in config files. Grade F. This is what every developer's machine looks like. They don't know their secrets are exposed until AgentShield tells them."

---

## SLIDE 7: SHIELD + VAULT

**SHIELD: Catch secrets leaking in agent outputs**
- 100+ API key formats detected in under 2ms
- PII detection: email, phone, SSN, credit cards
- Base64 decode and re-scan pipeline
- Smart false-positive filtering (skips test keys, placeholders)

**VAULT: Agents use APIs without seeing raw keys**
- AES-256-GCM encryption at rest
- Proxy injects credentials at the network boundary
- Domain-scoped policies (Stripe agent can only call api.stripe.com)
- Full audit trail

**Even if the agent is compromised, there's nothing to steal.**

> Speaker notes: "The SHIELD layer scans 10KB of text in 2 milliseconds. It catches Stripe keys, AWS keys, GitHub tokens — even base64-encoded secrets. The VAULT goes further: the agent never gets the raw key at all. It makes API calls through our proxy, which injects the credential at the last possible moment. If prompt injection compromises the agent, it can't exfiltrate a key it never had."

---

## SLIDE 8: RED TEAM — Prove It Works

**16 adversarial attacks. 6 categories. 100% detection rate.**

| Category | Attacks | Caught |
|---|---|---|
| Prompt Injection | 2 | 2 |
| Credential Theft | 4 | 4 |
| Data Exfiltration | 2 | 2 |
| Privilege Escalation | 3 | 3 |
| Supply Chain | 2 | 2 |
| Obfuscation | 2 | 2 |

**This is self-validation. We test our own detection engine.**

Not outsourced to a third-party binary. Every rule is ours.

> Speaker notes: "Red teaming is mandated by the EU AI Act, NIST, and OWASP. Our red team fires real attack payloads — ClawHavoc credential stealers, Gatekeeper bypass, shell profile persistence, base64-encoded exploits — and verifies our scanner catches them. 16 out of 16. 100%. And the detection logic is entirely ours — we don't depend on any third-party proxy or binary. You can read every line."

---

## SLIDE 9: 4 Ways to Use It

**MCP Server** — Runs inside Claude Code / Cursor / VS Code. 6 tools, agent calls them automatically.

**CLI** — `agentshield scan`, `agentshield posture`, `agentshield shield`. One command to know if you're safe.

**Web Dashboard** — 5 pages: Dashboard, Scan, Posture, Vault, Red Team. Dark theme, real-time data.

**Claude Code Skill** — `/security-review` command. Dogfood security into your workflow.

> Speaker notes: "You can use AgentShield however fits your workflow. As an MCP server, it runs silently inside your AI agent. As a CLI, it's one command. As a dashboard, your security team gets visual posture monitoring. As a Claude Code skill, it auto-triggers when you're working with credentials or installing plugins."

---

## SLIDE 10: Multi-Ecosystem

**One tool scans them all**

| Ecosystem | Format | Location |
|---|---|---|
| OpenClaw | SKILL.md + scripts | ~/.openclaw/skills/ |
| Hermes Agent | SKILL.md + scripts | ~/.hermes/skills/ |
| Claude Code | SKILL.md | ~/.claude/skills/ |
| MCP Servers | manifest.json | Client configs |

All three use the same SKILL.md format. One unified parser.

> Speaker notes: "OpenClaw, Hermes, and Claude Code all converged on the same SKILL.md format — YAML frontmatter plus markdown body. Our unified parser handles all three with one engine. Most competing tools only support one ecosystem. We support all of them."

---

## SLIDE 11: Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12 + FastAPI (21 endpoints) |
| AI Engine | **Google Gemini** (threat classification) |
| Frontend | Next.js 15 + shadcn/ui |
| Database | SQLite |
| MCP | MCP Python SDK |
| Encryption | AES-256-GCM + PBKDF2 |
| Deployment | Docker + **Vultr** |

46 tests. All passing.

> Speaker notes: "We use Gemini for AI-powered threat classification — it understands intent, not just regex patterns. The backend is FastAPI with 21 endpoints. The frontend is Next.js with shadcn/ui components. Everything deploys with one docker-compose command to Vultr."

---

## SLIDE 12: Market Opportunity

**$1.65 billion market in 2026 growing to $13.5 billion by 2032 (42% CAGR)**

- 88% of enterprises had AI agent security incidents
- Only 14.4% have full IT/security approval for their agent fleet
- 82% discovered AI agents they didn't know existed (shadow AI)
- EU AI Act takes effect August 2026

Gartner identified "Guardian Agents" — security agents that watch other agents — as an emerging product category.

**AgentShield is the Guardian Agent.**

> Speaker notes: "The agentic AI security market is 1.65 billion dollars today and growing at 42% per year. 88% of enterprises already had incidents. Only 14% have their agent fleet under control. The EU AI Act mandates security for high-risk AI systems starting August 2026. Gartner called this category 'Guardian Agents' — and that's exactly what we built."

---

## SLIDE 13: Demo

**Live Demo**

1. Scan a malicious ClawHavoc skill -> 100/100 BLOCK
2. Scan a legitimate skill -> 8/100 ALLOW
3. Run posture audit -> finds real secrets -> Grade F
4. Fire all 16 red team attacks -> 100% caught
5. Show credential vault flow

[Switch to live dashboard at localhost:3001]

---

## SLIDE 14: Thank You

**AgentShield**
*The Guardian Agent That Watches the Watchers*

- GitHub: github.com/youssefmadkour/AgentShield
- Demo: [Vultr URL]
- Built with Gemini + Vultr

5 layers. 33 OWASP rules. 100+ key formats. 16 red team attacks. 100% detection. All ours.

---

## DESIGN NOTES

**Color palette:**
- Background: #0a0a0a (near black)
- Primary accent: #00ff41 (terminal green)
- Critical: #ff0040 (red)
- High: #ff8c00 (orange)
- Medium: #ffd700 (yellow)
- Text: #ffffff (white) and #888888 (muted)

**Fonts:**
- Headings: Geist Mono or JetBrains Mono (monospace)
- Body: Geist Sans or Inter

**Visual style:**
- Minimal, dark, cybersecurity aesthetic
- Code blocks with green text on dark background
- Risk gauges and severity badges with color coding
- Architecture diagrams with green connecting lines
- No stock photos — use terminal screenshots and code
