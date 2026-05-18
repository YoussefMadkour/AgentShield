# Competitive Analysis — AgentShield vs Market (May 2026)

## Red Teaming is Industry Standard (Not Copied)

- EU AI Act mandates robustness testing (August 2026)
- NIST AI Agent Standards Initiative (Feb 2026) — red teaming is core pillar
- OWASP Agentic Top 10 explicitly calls for adversarial testing
- Microsoft AGT has `agt red-team` as first-class CLI command
- 81% task-hijacking success rate for novel agent attacks (NIST research)

### Our Red Team vs Pantheon's

| Aspect | AgentShield | Pantheon |
|---|---|---|
| What gets tested | Our OWN detection layers (self-validation) | Live AI agents through DPI proxy |
| Purpose | Proves scanner accuracy | Probes agent behavior |
| Attacks | 16 across 6 categories | 5 hardcoded types |
| Architecture | Deterministic static analysis | LLM + third-party Lobster Trap |
| Detection ownership | All ours | Outsourced to Lobster Trap |

Fundamentally different approaches. Ours = WAF regression test suite. Theirs = agent behavioral probe.

## Tool-by-Tool Comparison

### Snyk agent-scan
- **They have**: Runtime proxy mode, rug-pull/tool pinning, auto-discovery, multi-platform
- **We have**: Red team, VAULT, output scanning, posture grading, dashboard, ClawHavoc sigs, multi-ecosystem SKILL.md

### Microsoft Agent Governance Toolkit
- **They have**: Policy engine (YAML/OPA/Cedar), zero-trust identity (Ed25519+ML-DSA-65), trust scoring, SPIFFE, Agent SRE, shadow AI discovery, VS Code extension, multi-language SDKs, compliance mapping
- **We have**: Lightweight developer-first tool, SKILL.md parsing, output scanning, self-testing red team, single-binary simplicity
- **Our angle**: "One CLI command to know if you're safe" vs their enterprise governance platform

### Infisical Agent Vault  
- **They have**: Full MITM proxy, egress filtering, transparent integration, Go-based
- **We have**: Everything except vaulting (scanning, posture, output, red team). Their vault is production-grade; ours is PoC.

### Cisco AI Defense MCP Scanner
- **They have**: YARA rules, VirusTotal, pip-audit, production-readiness checks, air-gapped support
- **We have**: Multi-ecosystem, output scanning, credential vault, red team, dashboard

### SineWave Agent Security Scanner
- **They have**: 1,700+ rules (vs our ~90), AST across 12 languages, taint analysis, package hallucination detection, SBOM, auto-fix, SARIF output
- **We have**: Credential VAULT, red team, posture A-F grading, full dashboard

### affaan-m/agentshield (NAME COLLISION!)
- **They have**: 102 rules, Opus 4.6 3-agent red team pipeline, auto-fix, secure init, supply chain verification, evidence bundles
- **We have**: Multi-ecosystem (OpenClaw+Hermes), credential VAULT, SHIELD output scanning, MCP server, full dashboard

## Our Unique Differentiators (No One Else Has ALL)

1. **Full lifecycle**: GATE → POSTURE → SHIELD → VAULT → RED TEAM (5 layers in one tool)
2. **Multi-ecosystem SKILL.md**: OpenClaw + Hermes + Claude Code (most focus on one)
3. **ClawHavoc threat intelligence**: Real C2 IPs, campaign patterns, AMOS detection
4. **Self-validating detection**: Red team proves our scanner works (100% catch rate)
5. **Credential proxy + scanning**: VAULT + GATE + SHIELD in one tool
6. **All detection logic is ours**: No third-party black boxes

## What We Added After This Analysis

1. OWASP Agentic Top 10 mapping — 33/33 patterns mapped to ASI-01/02/03/05
2. Rug-pull / tool pinning detection — hashes MCP tool definitions, alerts on silent changes
