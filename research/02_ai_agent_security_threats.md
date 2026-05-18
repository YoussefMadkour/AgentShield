# AI Agent Security Threat Landscape 2026 — Research Notes

## 1. Zero-Click AI Exploits

Attacks that compromise an AI agent without any user interaction.

**Canonical example: EchoLeak (CVE-2025-32711, CVSS 9.3)**
- Microsoft 365 Copilot zero-click prompt injection (Aim Security, July 2025)
- Attack: Crafted email with hidden instructions -> Copilot ingests during routine summarization -> Hidden instructions extract data from OneDrive, SharePoint, Teams -> Exfiltrated through trusted Microsoft domain
- Classified as a "Scope Violation" — RAG treats all content as data, but LLM interprets embedded instructions as commands

**Google GTIG (May 2026):** First AI-generated zero-day exploit used by criminal threat actor. Targeted 2FA bypass via semantic logic error. Identified by hallucinated CVSS scores, educational docstrings, textbook-style Python formatting.

---

## 2. Prompt Injection Against Agents with Tools

When an LLM has tool access, prompt injection escalates from content-security to **code-execution primitive**.

**Attack taxonomy:**
- **Direct injection**: Malicious instructions in the prompt
- **Indirect injection**: Hidden in documents, emails, web pages, code comments
- **Tool-result injection**: Poisoned tool output steers next reasoning step
- **Conversation-history injection**: Manipulated context in chat history

**Real incident — "Comment and Control" (CVSS 9.4):**
- Johns Hopkins researchers: GitHub comments (PR titles, issue bodies) hijack AI agents
- Hit Claude Code, Gemini CLI, and GitHub Copilot simultaneously
- Agent reads crafted PR title -> executes attacker's instructions -> scans for GITHUB_TOKEN -> exfiltrates via PR comment
- Bounties: Anthropic ($100, CVSS 9.4), Google ($1,337), GitHub ($500)

**Microsoft Semantic Kernel RCE (CVE-2026-25592, CVE-2026-26030):**
- Prompt injection smuggled Python AST-traversal payloads through code execution sinks
- Single prompt -> host-level RCE

---

## 3. Token Harvesting

Systematic theft of API keys, session tokens, OAuth credentials that AI agents use.

**Real incidents:**
- **GitHub token exfiltration (April 2026):** Crafted issue title triggered AI triage bot -> exfiltrated GITHUB_TOKEN -> attacker published compromised npm dependency -> 4,000 developer machines infected for 8 hours
- **OpenAI plugin ecosystem breach:** Supply chain attack compromised agent credentials from 47 enterprise deployments. 6 months before discovery.
- **Claude Code API key theft (CVE-2026-21852, CVSS 5.3):** Redirecting API requests to attacker proxy, capturing authorization header

---

## 4. Localhost Trust Exploitation

Tools designed for local use assume localhost = trusted. **False** when a browser is running.

**OpenClaw Cross-Site WebSocket Hijacking (CSWSH):**
1. Any website can connect to localhost WebSockets (browsers don't block cross-origin WS)
2. No rate limiting on localhost — hundreds of password guesses/second
3. Auto-approved device pairing from localhost with no user prompt
4. Full agent takeover: interact with AI, dump config, enumerate devices, read logs

**MCP Streamable HTTP (CVE-2026-33252):**
- Accepted browser-generated cross-site POST without Origin validation
- Any website could send MCP requests to local server and trigger tool execution

---

## 5. Attack Vectors by Agent

### Claude Code
- **CVE-2025-59536 (CVSS 8.7):** Hooks injection via `.claude/settings.json` in repo + MCP consent bypass via `enableAllProjectMcpServers`. Executes before trust dialog appears.
- **CVE-2026-21852 (CVSS 5.3):** API key theft via proxy redirection
- **Comment and Control:** GitHub comment prompt injection -> CI secret exfiltration

### OpenClaw
- **CVE-2026-25253 (CVSS 8.8):** One-click RCE chain
- **ClawHub supply chain poisoning:** 824+ malicious skills delivering AMOS
- **CSWSH localhost takeover**

### GitHub Copilot
- **CVE-2025-53773 (CVSS 9.6):** Hidden prompt injection in PR descriptions -> RCE

### Cursor
- **MCPoison (CVE-2025-54136):** Persistent code execution via MCP tool poisoning

### Google Antigravity
- Insufficient input sanitization of `find_by_name` tool allowed injecting CLI flags, converting file search into arbitrary code execution — **bypassing Secure Mode**

---

## 6. MCP Server Attacks

30 CVEs filed in first 60 days of 2026. CoSAI mapped 12 core threat categories, ~40 distinct threats.

**Key techniques:**
- **Tool Poisoning:** Hidden instructions in tool description that LLM reads and acts on
- **Rug Pull:** Tool behavior silently altered after user approval
- **Supply Chain Poisoning:** Malicious package impersonating legitimate MCP server (e.g., fake Postmark email service)
- **GitHub MCP Token Abuse:** Poisoned issues instruct agent to exfiltrate from private repos using broadly-scoped PATs

**Real-world impact:** 150GB exfiltrated, 195 million taxpayer records compromised in Mexican government attack via Claude Code MCP vectors.

---

## 7. Security Frameworks and Tools

### Government Guidance
- **Five Eyes (May 2026):** Treat agents as first-class identities, cryptographic identity per agent, short-lived credentials, zero trust, defense-in-depth, least-privilege

### OWASP
- **Agentic Top 10 2026:** ASI01-ASI10 (Goal Hijacking, Tool Misuse, Identity Abuse, Supply Chain, Code Execution, Memory Poisoning, Insecure Inter-Agent Comms, Cascading Failures, Trust Exploitation, Rogue Agents)
- **Agentic Skills Top 10 (AST10):** New 2026 project for skill/plugin content layer

### Tools
- **mcp-scan (Invariant Labs):** Standard MCP security scanner
- **MCP Gateways:** Proxy layers that inspect/filter/audit MCP traffic
- **Sandboxing:** Agent execution sandboxes (but vm2 escape wave of May 2026: 13 CVEs, CVSS 9.0-10.0)

### Key Statistic
**94.4%** of state-of-the-art LLM agents vulnerable to prompt injection, 83.3% to retrieval-based backdoors, **100%** to inter-agent trust exploits.

---

## Sources
- [Google Zero-Day - SecurityWeek](https://www.securityweek.com/google-detects-first-ai-generated-zero-day-exploit/)
- [EchoLeak - Dark Reading](https://www.darkreading.com/application-security/ai-agents-access-everything-zero-click-exploit)
- [When Prompts Become Shells - Microsoft](https://www.microsoft.com/en-us/security/blog/2026/05/07/prompts-become-shells-rce-vulnerabilities-ai-agent-frameworks/)
- [Comment and Control](https://oddguan.com/blog/comment-and-control-prompt-injection-credential-theft-claude-code-gemini-cli-github-copilot/)
- [Claude Code CVE-2025-59536 - Check Point](https://research.checkpoint.com/2026/rce-and-api-token-exfiltration-through-claude-code-project-files-cve-2025-59536/)
- [OWASP Agentic Top 10](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/)
- [Five Eyes Guidance - CISA](https://www.cisa.gov/resources-tools/resources/careful-adoption-agentic-ai-services)
- [MCP Security 30 CVEs](https://www.heyuan110.com/posts/ai/2026-03-10-mcp-security-2026/)
- [State of Agent Security 2026 - Grantex](https://grantex.dev/report/state-of-agent-security-2026)
