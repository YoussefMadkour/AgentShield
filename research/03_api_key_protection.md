# API Key Protection for AI Agents — Research Notes

## 1. How Developers Pass API Keys to Agents (Naive to Secure)

1. **Hardcoded in source** — worst practice; 65% of AI-generated apps contain critical vulns (Checkmarx 2026)
2. **`.env` files** — standard "better" approach, but agent process can read at runtime
3. **Platform env vars** (Vercel, Render, Railway) — injected at deploy, process still has access
4. **Secrets managers** (Vault, AWS SM, Doppler) — app fetches at startup, still receives raw secret
5. **OS keychains** (macOS Keychain, Windows Credential Manager) — agent can read with OS-level permission

**Fundamental problem:** In all cases, the secret lands in the agent's process memory. If the agent is LLM-driven, the secret can leak via prompt injection, context window exfiltration, or tool misuse.

---

## 2. Risks of Direct Key Access

- **Prompt injection credential theft** — attacker instructions in context exfiltrate secrets
- **Context window leakage** — secrets appear in logs, error messages, echoed responses
- **Excessive privilege** — raw API key grants full account access; agent only needs subset
- **Non-revocability** — static keys don't expire; unlimited exposure window

OWASP Agentic Top 10 codifies: ASI02 (Tool Misuse), ASI03 (Identity & Privilege Abuse)

---

## 3. Credential Proxy / Vault Approaches

### Infisical Agent Vault (open source, April 2026)
- TLS-intercepting forward proxy
- Set `HTTPS_PROXY` to Agent Vault; it terminates TLS, matches policy, strips agent credentials, injects real credential, opens new TLS to upstream
- **Agent never sees raw API key**
- Extras: egress filtering, request logging
- Status: open source research preview
- Repo: github.com/Infisical/agent-vault

### Runloop Agent Gateway
- L7 proxy between agent sandbox and external APIs
- Keys stored in Runloop's secret manager, gateway injects auth
- Combined with network policies: agent only talks to allowed endpoints
- **No secrets inside the agent's runtime**

### HashiCorp Vault (dynamic secrets)
- Agent authenticates via workload identity -> Vault issues ephemeral credential (15-30 min) -> auto-expires
- Pattern: Kubernetes service account -> dynamic DB credentials

### Aembit (zero secrets)
- Eliminates secrets entirely via workload identity attestation
- Agent authenticates by cryptographic proof of runtime environment
- Credential injection layer handles provider-specific auth (Bearer for OpenAI, x-api-key for Anthropic, x-goog-api-key for Gemini)

### Keeper Agent Kit (enterprise, April 2026)
- Integrates Keeper Secrets Manager into AI coding agents
- Credential access without exposing raw secrets to agent context

---

## 4. Letting LLM USE API Without Seeing Key

### Token-Scoped Proxies
- **Keychains.dev:** Drop-in `curl` replacement. Agent uses template variables like `{{STRIPE_PRIVATE_KEY}}`. Credentials injected server-side. 6,754+ APIs. Per-agent revocation.
- **Agent Vault:** Route traffic through proxy that injects at network boundary

### OAuth Delegation
- **OAuth 2.1 + PKCE:** User authenticates, agent receives scoped access token
- **RFC 8693 Token Exchange:** Agent exchanges base token for narrowly scoped, ephemeral tokens per tool invocation
- **Audience restriction:** Stolen token from one component can't be used against another

### Ephemeral / JIT Credentials
- OWASP ASI03 mitigation: short-lived, task-scoped JIT credentials
- Treat agents as managed Non-Human Identities (NHIs) with per-agent identity policies

---

## 5. The ".env File" Problem with Vibe Coding

- AI generates code that reads from `.env` -> dev puts keys in `.env` -> agent process reads `.env` -> secrets in LLM context
- Compounding risks: AI echoes secrets in output; prompt injection exfiltrates .env; AI hardcodes secrets in source; .env committed to git
- **Real incident:** Moltbook had public read/write Supabase database — consequence of vibe-coded infra (Wiz, Feb 2026)
- **Deeper problem:** `.env` was designed for humans who won't paste keys into chat — not for autonomous agents that can be tricked

---

## 6. Existing Security Layer Tools

| Tool | Type | Key Feature | Status |
|---|---|---|---|
| Infisical Agent Vault | HTTPS proxy + vault | TLS-intercepting, credential injection, egress filtering | Open source, preview |
| Runloop Agent Gateway | L7 proxy | API key substitution, network policy | Production |
| Keychains.dev | Credential delegation SaaS | Drop-in curl replacement, 6754+ APIs | Production |
| Aembit | Workload identity | Zero static credentials, runtime attestation | Enterprise |
| Keeper Agent Kit | Secrets manager | Integrates into Claude Code/Cursor | Enterprise |
| Microsoft AGT | Runtime security | Policy enforcement, crypto identity, tool call interception | Open source (MIT) |
| Asqav | Governance SDK | ML-DSA-65 signed audit trails, policy enforcement | Open source |
| Doppler | Secrets management | LLM-specific secret isolation | Production |

---

## 7. Cryptographic Signing of Agent Commands

### Microsoft Agent Governance Toolkit
- W3C DID backed by Ed25519 keypair per agent
- Agent Marketplace: Ed25519 signing + manifest verification
- Inter-Agent Trust Protocol (IATP): dynamic trust scoring (0-1000, five tiers)
- Available in Python, TypeScript, .NET, Rust, Go

### Asqav SDK
- ML-DSA-65 (NIST FIPS 204, quantum-safe, 192-bit security)
- Signature size: ~3.3 KB, faster than RSA-2048
- m-of-n multi-party signing for critical actions
- EU AI Act Article 12 compliance (tamper-evident logging by August 2026)
- Integration via `@asqav.secure` decorator

### How Signing Works in Practice
1. Agent assigned keypair at provisioning
2. Before tool call: sign action payload (tool name, args, timestamp, agent ID)
3. Policy engine evaluates signed action
4. Signed action + result logged (tamper-evident)
5. High-risk actions require multi-party co-signing

### Five Eyes Requirements (April 2026)
- Verified, cryptographically secured agent identities
- Short-lived credentials with encrypted communications
- Continuous runtime authentication
- Centralized policy decision points per action

---

## The Emerging Architecture Consensus

```
[LLM / Agent Brain]         -- never sees credentials
       |
[Tool Execution Layer]      -- calls APIs, credentials injected externally
       |
[Credential Proxy/Gateway]  -- holds secrets, injects per-request, enforces policy
       |
[External APIs]
```

**Critical principle:** Credentials are only needed at the tool execution boundary. The LLM does not use them. Only the outbound HTTP request needs them, and a proxy injects them there.

---

## Sources
- [Infisical Agent Vault](https://github.com/Infisical/agent-vault)
- [Runloop Agent Gateway](https://runloop.ai/blog/protect-api-keys-with-agent-gateway)
- [Aembit](https://aembit.io/blog/securing-ai-agents-without-secrets/)
- [Microsoft AGT](https://github.com/microsoft/agent-governance-toolkit)
- [Keychains.dev](https://keychains.dev/)
- [HashiCorp AI Agent Identity](https://developer.hashicorp.com/validated-patterns/vault/ai-agent-identity-with-hashicorp-vault)
- [OWASP Agentic Top 10](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/)
- [Five Eyes Guidance - CISA](https://www.cisa.gov/resources-tools/resources/careful-adoption-agentic-ai-services)
- [Vibe Coding Risks - Evil Martians](https://evilmartians.com/chronicles/four-most-common-security-risks-when-vibe-coding-your-app)
