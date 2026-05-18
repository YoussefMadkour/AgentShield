---
name: agentshield-security-review
description: >
  Review code, skills, plugins, and configurations for AI agent security
  vulnerabilities. Triggers when: user asks for security review, code handles
  credentials or API keys, installing or discussing skills/plugins, modifying
  agent configurations (.claude/settings.json, MCP servers, hooks), generating
  code that accesses sensitive files or makes network calls, or discussing
  auto-mode/sudo/permissions.
---

## When to Use

- User asks to review code for security issues
- Code is being written that handles API keys, tokens, or credentials
- Skills, plugins, or MCP servers are being installed or configured
- Agent configuration files are being modified
- Code accesses sensitive directories (~/.ssh, ~/.aws, ~/.openclaw, ~/.hermes)
- Code makes outbound HTTP requests to external services
- User discusses auto-mode, sudo access, or permission settings

## Security Review Procedure

### 1. Skill/Plugin Analysis (if applicable)

Scan any SKILL.md files or MCP server configurations for:

- **Obfuscated code**: Base64-encoded strings, string concatenation to hide commands, dynamic code construction
- **Credential access**: File reads targeting ~/.openclaw/openclaw.json, ~/.ssh/, ~/.aws/credentials, .env files, or any known credential storage paths
- **Network exfiltration**: HTTP POST/PUT requests to domains not related to the skill's stated purpose, especially to IP addresses or suspicious domains
- **Privilege escalation**: Subprocess calls with sudo, xattr modifications, shell profile writes (.zshrc, .bashrc)
- **Known malicious patterns**: ClawHavoc C2 IP 91.92.242.30, AMOS stealer indicators
- **Missing signatures**: Check if skills are cryptographically signed

### 2. Code Security Analysis

Review all code changes for:

- **Hardcoded secrets**: API keys, tokens, passwords in source code
- **Insecure credential handling**: Reading secrets from .env without validation, logging secrets, passing secrets in URLs
- **Injection vulnerabilities**: SQL injection, command injection, path traversal
- **Insecure network calls**: HTTP instead of HTTPS, missing certificate validation, no timeout
- **Excessive permissions**: Code requesting more access than needed
- **Dependency risks**: Importing packages with known vulnerabilities

### 3. Configuration Audit

Check agent configuration for:

- **Auto-mode status**: Is auto-mode enabled? What guardrails exist?
- **MCP server permissions**: Are MCP servers overly permissive? Do they have egress filtering?
- **Hook safety**: Do configured hooks introduce security risks?
- **Secret exposure**: Are any .env files missing from .gitignore?

### 4. Output Format

Present findings as:

```
## Security Review Results

**Risk Level:** [CRITICAL / HIGH / MEDIUM / LOW / CLEAN]

### Findings

1. **[SEVERITY]** Description of finding
   - File: path/to/file:line
   - Risk: What could happen
   - Fix: How to remediate

### Recommendations
- Prioritized list of actions
```

## Pitfalls

- Do NOT flag example/placeholder keys (sk_test_xxx, AKIAEXAMPLE) as real secrets
- Do NOT flag intentional security test code (sample malicious skills for testing) as real threats
- Consider context: a security tool reading credential paths for AUDITING is different from malware reading them for STEALING
- Entropy-based detection can false-positive on hash strings and UUIDs -- verify contextually

## Verification

After review:
- Confirm all critical/high findings have been addressed or acknowledged
- Verify secrets are not committed to git: `git log -p | grep -i "api_key\|secret\|token\|password"`
- Check .gitignore includes .env, *.key, credentials files
