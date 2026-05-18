# AI Agent Tools Research (May 2026)

---

## OpenClaw

An open-source, self-hosted personal AI agent that runs locally on your machine. Originally launched by Peter Steinberger in 2025 as "Clawdbot," renamed to "Moltbot," then officially became **OpenClaw** in January 2026. It's now the most-starred repo in GitHub history (~347k stars as of April 2026).

**What it does:**
- Reads/writes files, runs shell commands, browses websites, sends emails, controls APIs
- Connects LLMs to your local files and messaging apps (WhatsApp, Discord)
- 100+ preconfigured "AgentSkills" for shell, filesystem, and web automation
- Bring your own API key — no subscription

**Links:**
- [OpenClaw GitHub](https://github.com/openclaw/openclaw)
- [OpenClaw Official Site](https://openclaw.ai/)
- [OpenClaw - KDnuggets](https://www.kdnuggets.com/openclaw-explained-the-free-ai-agent-tool-going-viral-already-in-2026)

---

## Hermes Agent

An open-source, **self-improving** AI agent from **Nous Research**. It's designed to be persistent and autonomous, unlike session-based tools.

**Key differentiators from Claude Code:**
- **Asynchronous & autonomous** — runs in the background, always-on
- **Self-improving** — learns from experience, creates reusable skills, remembers across sessions
- **Flexible deployment** — local machine, VPS, GPU cluster, or serverless
- Best for recurring workflows outside a single coding session (nightly test suites, daily reports, etc.)

**Common pairing:** Many devs use Claude Code for repo work + Hermes Agent for always-on workflows.

**Links:**
- [Hermes Agent Docs](https://hermes-agent.nousresearch.com/docs/integrations/providers)
- [Hermes Agent vs Claude Code - MindStudio](https://www.mindstudio.ai/blog/hermes-agent-vs-claude-code-comparison)
- [Anatomy of an Agent - Medium](https://medium.com/design-bootcamp/the-anatomy-of-an-agent-what-lives-inside-claude-code-openclaw-and-hermes-agent-41cc467f42a6)

---

## Claude Code: Skills, Commands, Auto Mode & Permissions

### Skills
Specialized capabilities located at `.claude/skills/` (project-level) or `~/.claude/skills/` (personal). Invoked via `/skill-name` slash commands. Examples include `/commit`, `/review-pr`, `/feature-dev`, `/simplify`, `/schedule`, etc.

### Commands
Custom prompts defined in `.claude/commands/` directories. Type `/` in a session to see all available commands. They control model switching, permissions, context clearing, and workflows.

### Auto Mode
- A background AI classifier evaluates each tool call before execution
- Safe operations proceed without prompting; dangerous ones get blocked
- Auto-blocked by default: `curl | bash`, force-push to main, production deploys, mass deletions, IAM changes, sending sensitive data externally
- This is the **recommended replacement** for `--dangerously-skip-permissions`
- Rolled out to Team, Enterprise, API, and Max users between March–April 2026

### Permissions / "Sudo" Access
- There is no literal "sudo" command in Claude Code
- Auto Mode is the closest thing to elevated access
- Read-only operations and file edits are auto-approved
- Custom allow/deny rules take priority, then the safety classifier handles the rest

**Links:**
- [Claude Code Auto Mode - Anthropic](https://www.anthropic.com/engineering/claude-code-auto-mode)
- [Claude Code Commands Docs](https://code.claude.com/docs/en/commands)
- [Auto Mode Blog - Claude](https://claude.com/blog/auto-mode)
- [Claude Code Cheat Sheet](https://computingforgeeks.com/claude-code-cheat-sheet/)

---

## Comparison Summary

| Feature | Claude Code | OpenClaw | Hermes Agent |
|---|---|---|---|
| **Type** | Interactive CLI agent | Self-hosted local agent | Autonomous persistent agent |
| **Mode** | Synchronous / session-based | Local / always-available | Asynchronous / always-on |
| **Best for** | Repo work, coding tasks | Local automation, multi-app | Recurring workflows, self-improving tasks |
| **Open source** | No (Anthropic product) | Yes | Yes (Nous Research) |
| **Self-improving** | No (memory system only) | No | Yes |
| **Scheduling** | Requires external cron/CI | Built-in | Built-in |
