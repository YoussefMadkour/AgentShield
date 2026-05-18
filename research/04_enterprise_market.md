# Enterprise AI Agent Security Market — Research Notes

## 1. Companies Building AI Agent Security Tools

### Pure-Play Startups
- **Zenity** — Most prominent. Continuous security for AI agents across Copilot Studio, Salesforce Agentforce, ChatGPT Enterprise, Azure AI Foundry, AWS Bedrock, Google Vertex. Gartner-recognized. Fortune 500 customers.
- **Pillar Security** — Gartner "Market Guide for Guardian Agents" Representative Vendor. Unified AI security: fingerprinting, asset inventory, adversarial testing, adaptive guardrails.
- **Lyrie.ai** — Exited stealth May 2026, $2M pre-seed. "Security layer for the AI agent era."
- **Capsule Security** — $7M Seed (Lama Partners, Forgepoint Capital). Enterprise AI agent security.
- **Token Security** — "Rising in Cyber 2026." Identity-first AI agent security, non-human identities.
- **CalypsoAI** — Inference-time protection: agentic red-teaming, real-time defense, observability.
- **Protect AI** — Model integrity, supply chain assurance, weight-level protections.
- **Robust Intelligence** — AI red-teaming; resilience against prompt injection, data leaks.

### Established Players
- **Microsoft** — Entra Agent ID, Agent 365, Azure AI governance
- **Palo Alto Networks** — Unit 42 agentic AI threat research
- **CyberArk** — AI agent security market analysis
- **ServiceNow** — "Autonomous Security & Risk" for agent identity/permissions
- **Databricks** — Unity AI Gateway as governance layer
- **Veza** — Access Graph for AI agents

### Frameworks
- **Forrester AEGIS** — Six dimensions: governance, identity, data, applications, threat response, Zero Trust
- **CIS MCP Security Guide** — Governs AI agent access via MCP
- **CoSAI (OASIS)** — MCP security white paper

---

## 2. Market Size

- **Agentic AI security market:** $1.65B in 2026 -> $13.52B by 2032 (42% CAGR)
- **Broader agentic AI enterprise:** $9B in 2026
- **AI agent market overall:** $7.84B (2025) -> $52.62B by 2030 (41% CAGR)
- **Top 25 AI agent companies:** $25B+ raised combined
- **AI agent security startups:** $3.6B collectively; six announced $392M during RSAC 2026 week
- **Gartner:** AI governance issues to cause security budgets to surge by $29B over 2025
- **North America:** 41.92% of market

---

## 3. Enterprise Agent Permission Management

### Current State (alarming)
- Only **14.4%** have full IT/security approval for agent fleet
- **45.6%** use shared credentials for agent-to-agent auth — zero individual accountability
- **48.9%** cannot monitor what autonomous agents are doing
- **82%** discovered at least one unknown AI agent (shadow AI)
- Only **16%** effectively govern AI access to core business systems

### Emerging Best Practices
- Microsoft Entra Agent ID: identity, permissions, lifecycle controls
- Least privilege + access reviews + runtime monitoring + offboarding
- MCP: each capability granted individually, explicit permissions, auditable actions
- Compliant: unique agent identity, task-scoped authorization, runtime policy, human accountability, immutable audit trails

---

## 4. Compliance/Regulatory

- **EU AI Act:** High-risk provisions take effect **August 2026**
- **NIST AI RMF:** Four functions: Govern, Map, Measure, Manage
- **ISO/IEC 42001:** International AI management system standard
- **Gartner:** By 2026, half of world's governments expect AI law adherence
- **85%** of major enterprises experimenting with AI agents; only **5%** in production (Cisco)

---

## 5. Vibe Coding in Enterprises

- **1/3 of enterprise dev teams** use AI to generate large code blocks (JetBrains)
- **84%** of developers integrate AI tools (Gartner)
- **40-62%** of AI-generated code contains vulnerabilities
- **XSS in 86%** of AI-generated code samples across 5 major LLMs
- AI-assisted commits expose secrets at **2x rate** (3.2% vs 1.5%)
- Scan of 5,600 vibe-coded apps: **2,000 critical vulns, 400 exposed secrets, 175 PII exposures** (Escape.tech)
- **35 new CVEs** from AI-generated code in March 2026 alone (Georgia Tech)
- ISACA: **36% reduction** in remediation time with three-layer governance, no velocity loss

---

## 6. Top Enterprise Concerns (Ranked)

1. **Unauthorized data access** — 2/3 suspect agents accessed data beyond scope
2. **Data leakage** — 68.8% of boards concerned about sensitive data via AI
3. **Shadow AI agents** — 82% discovered unknown agents; morphing into "shadow operations"
4. **Lack of visibility** — 48.9% blind to non-human traffic
5. **Security incidents** — 88% had confirmed/suspected incidents last year
6. **Identity/credential management** — Non-human identities outnumber human; 45.6% shared creds
7. **Prompt injection** — Agents manipulated to take "legitimate-appearing" actions
8. **MCP attack surface** — Community connectors without security review

---

## 7. How Enterprises Frame the Problem

- **Not just DevSecOps:** CIO argues AI requires **"DevSecEng"** — a new discipline
- **Forrester AEGIS:** Unifies identity, data protection, DevSecOps, threat monitoring
- **CISO scope expansion:** Almost all CISOs now include AI governance
- **"Guardian Agents"** — Gartner-recognized product category: security agents watching other agents
- **"AI Tragedy of the Commons"** — RSAC 2026 framing
- **Consensus:** Emerging as its own discipline at intersection of identity security, API security, DevSecOps, and AI governance

---

## Sources
- [Agentic AI Security Market - MarketsandMarkets](https://www.marketsandmarkets.com/PressReleases/agentic-ai-security.asp)
- [88% Enterprise Incidents - VentureBeat](https://venturebeat.com/security/most-enterprises-cant-stop-stage-three-ai-agent-threats-venturebeat-survey-finds/)
- [Unauthorized Data Access - Akeyless](https://www.prnewswire.com/news-releases/two-thirds-of-enterprises-suspect-ai-agents-have-already-accessed-unauthorized-data-akeyless-finds-302769768.html)
- [Shadow AI - CSA](https://cloudsecurityalliance.org/blog/2026/04/28/the-shadow-ai-agent-problem-in-enterprise-environments)
- [Forrester AEGIS](https://www.forrester.com/technology/aegis-framework/)
- [Vibe Coding Risks - Trend Micro](https://www.trendmicro.com/en_us/research/26/c/the-real-risk-of-vibecoding.html)
- [Lyrie Pre-Seed - TechCrunch](https://techcrunch.com/press-release/lyrie-completes-2-million-preseed-round-to-build-the-security-layer-for-the-ai-agent-era/)
- [ServiceNow AI Agent Governance](https://www.cxtoday.com/security-privacy-compliance/servicenow-ai-agent-governance-knowledge-2026/)
- [CIS MCP Security Guide](https://securityboulevard.com/2026/04/cis-mcp-security-guide-how-to-govern-ai-agent-access-in-enterprise-environments/)
