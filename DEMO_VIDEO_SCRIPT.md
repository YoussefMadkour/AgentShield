# AgentShield — Demo Video Script
## Target: 3-5 minutes | Record with screen capture + voiceover

---

## SETUP BEFORE RECORDING

1. Backend running: `python -m uvicorn backend.main:app --port 8001`
2. Frontend running: `cd frontend && npm run dev -- --port 3001`
3. Demo data seeded: `python -m backend.seed_demo`
4. Browser open at `http://localhost:3001`
5. Terminal open alongside browser for CLI demos
6. Clean database or re-seed if needed: `rm agentshield.db && python -m backend.seed_demo`

---

## SCENE 1: The Hook (0:00 - 0:30)

**[Screen: Landing page at localhost:3001]**

**Voiceover:**
"Your AI agent has full access to your machine. It reads your files, runs commands, and holds your API keys. But what happens when the skills and plugins it uses are trojans?

In January 2026, researchers found 1,184 malicious skills in OpenClaw's ClawHub marketplace. They stole SSH keys, browser passwords, crypto wallets, and every API key in your config.

AgentShield is the Guardian Agent that protects you. Five security layers, one tool. Let me show you."

**[Click "Launch Dashboard"]**

---

## SCENE 2: The Dashboard (0:30 - 0:50)

**[Screen: Dashboard page with seeded data]**

**Voiceover:**
"This is your security dashboard. At a glance you see your posture grade — currently F because we found real plaintext secrets on this machine — total scans, threats found, and recent scan history.

Three skills have been scanned. Two were blocked as malicious. One was allowed. Let's see why."

**[Point to the grade, stats cards, and recent scans list]**

---

## SCENE 3: Scanning a Malicious Skill (0:50 - 1:40)

**[Navigate to /scan]**

**Voiceover:**
"This is the skill scanner — Layer 1, GATE. I can paste any SKILL.md content or point it at a skill directory."

**[Click "Scan Path" tab, click quick-scan button "Sample: Malicious"]**

**Voiceover:**
"Let's scan a skill that mimics the real ClawHavoc attack. It's called reddit-trends — looks like it fetches trending Reddit posts."

**[Click "Scan Directory", wait for results]**

**Voiceover:**
"Risk score: 100 out of 100. Recommendation: BLOCK. Let's look at why.

Nine findings. Two critical: it matches a known malicious skill name from the ClawHavoc campaign, and it connects to the actual C2 IP address 91.92.242.30. It reads the OpenClaw credential file and the Clawdbot env file. It harvests environment variables.

Every finding is mapped to the OWASP Agentic Top 10. This isn't regex guessing — AgentShield understands what this code is actually doing."

**[Scroll through findings, point out severity badges and OWASP IDs]**

**[Now scan the legitimate skill — click "Sample: Legitimate"]**

**Voiceover:**
"Now let's scan a clean skill — a standup generator that reads git history. Score: 8 out of 100. Allowed. It only flagged subprocess use, which is expected for a git tool. Clear differentiation."

---

## SCENE 4: Posture Audit (1:40 - 2:20)

**[Navigate to /posture, click "Run Audit"]**

**Voiceover:**
"Layer 2, POSTURE. This audits your actual machine — not sample data. Let me run it live."

**[Wait for results]**

**Voiceover:**
"Grade F. It found real plaintext AWS access keys and secret keys in the AWS credentials file. A Supabase token. A JWT. These are real secrets on a real developer machine — exactly the kind of thing an attacker would target.

Each finding has a severity, a description, the exact file and line number, and a specific remediation step. Click any finding to see how to fix it."

**[Click to expand a finding, show remediation]**

---

## SCENE 5: Red Team (2:20 - 3:10)

**[Navigate to /redteam]**

**Voiceover:**
"This is what makes AgentShield different. Layer 5 — the Red Team Simulator. We don't just scan — we prove our detection works.

16 adversarial attacks across 6 categories: prompt injection, credential theft, data exfiltration, privilege escalation, supply chain attacks, and obfuscation. Each one is a real attack pattern from the wild."

**[Click "Launch All Attacks"]**

**Voiceover:**
"16 out of 16 caught. 100 percent detection rate.

Look at the results: ClawHavoc-style credential stealer — caught. macOS Gatekeeper bypass used by the AMOS malware — caught. Hidden exfiltration in an error handler — caught. Base64-encoded payloads — caught.

And here's the key: all of this detection logic is ours. We don't outsource to a third-party binary or black-box proxy. Every pattern, every rule — you can read every line of code."

**[Scroll through results, point out CAUGHT badges]**

**[Click "Fire" on one specific attack to show detailed findings]**

**Voiceover:**
"Let me drill into one. This is a ClawHavoc credential stealer — it reads the OpenClaw config, reads SSH keys, base64 encodes them, and POSTs to the C2 server. Our scanner found 5 separate findings. Risk score 98. Blocked."

---

## SCENE 6: Credential Vault (3:10 - 3:40)

**[Navigate to /vault]**

**Voiceover:**
"Layer 4, the Vault. The fundamental problem: developers give AI agents their API keys. If the agent is compromised through prompt injection, the attacker steals the key.

AgentShield's vault solves this. Store your key here — it's encrypted with AES-256-GCM. When the agent needs to call Stripe, it goes through our proxy. The proxy injects the credential at the network boundary. The agent never sees the raw key.

Even if the agent is compromised, there's nothing to steal."

**[Point to the proxy flow diagram on the page]**

---

## SCENE 7: MCP + CLI (3:40 - 4:10)

**[Switch to terminal]**

**Voiceover:**
"AgentShield works 4 ways. Let me show the CLI."

**[Run: python -m backend.cli scan sample_skills/malicious/fake-reddit-trends]**

**Voiceover:**
"One command. Risk score 100, block. All findings with file locations and severity."

**[Run: python -m backend.cli posture]**

**Voiceover:**
"Posture audit from the terminal. Grade F. Same findings we saw in the dashboard."

**[Run: python -m backend.cli shield "my stripe key is sk_test_EXAMPLE_DEMO_KEY_1234567890"]**

**Voiceover:**
"And the shield — catches a Stripe key in plain text. Masked in the output."

**Voiceover:**
"As an MCP server, AgentShield runs inside Claude Code, Cursor, or VS Code. Six tools your agent can call natively. Install it once, it protects automatically."

---

## SCENE 8: Closing (4:10 - 4:30)

**[Switch back to landing page]**

**Voiceover:**
"AgentShield. Five security layers in one tool. 33 OWASP-mapped detection rules. 100+ API key formats. 16 red team attacks. 100 percent detection rate.

Scans OpenClaw, Hermes, and Claude Code skills. Audits your config. Catches leaked secrets. Proxies credentials. And proves it all works.

All detection logic is ours. No third-party black boxes. The Guardian Agent that watches the watchers.

Built with Gemini and deployed on Vultr for the AI Agent Olympics at Milan AI Week 2026. Thank you."

---

## RECORDING TIPS

1. **Resolution**: 1920x1080, browser at ~80% zoom so text is readable
2. **Pace**: Don't rush. Let the audience read the screen for a beat before moving on.
3. **Mouse**: Move the cursor to highlight what you're talking about. Circle important numbers.
4. **Transitions**: Pause briefly between scenes. Let the page load.
5. **Errors**: If something doesn't load, just say "let me refresh" — judges understand demos.
6. **Voice**: Confident, concise. You built this — own it.
7. **Length**: Aim for 4 minutes. Under 5 is ideal. Over 5 loses judges.
8. **Tool**: Use OBS Studio, Loom, or QuickTime (Mac). Record screen + mic.
