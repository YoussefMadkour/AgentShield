"use client";

import Link from "next/link";
import Image from "next/image";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";

const STATS = [
  { value: "1,184", label: "Malicious skills found in ClawHub", color: "text-red-400" },
  { value: "94.4%", label: "Of LLM agents vulnerable to prompt injection", color: "text-orange-400" },
  { value: "88%", label: "Of enterprises had AI agent security incidents", color: "text-yellow-400" },
  { value: "100%", label: "Detection rate (16/16 red team attacks caught)", color: "text-[#00ff41]" },
];

const LAYERS = [
  {
    name: "GATE",
    title: "Skill Scanner",
    desc: "33 OWASP-mapped rules scan skills BEFORE they activate. ClawHavoc signatures, credential theft, exfiltration, privilege escalation.",
    badge: "ASI-01 to ASI-05",
  },
  {
    name: "POSTURE",
    title: "Config Auditor",
    desc: "Finds plaintext secrets in ~/.openclaw, ~/.aws, .env files. Grades your setup A through F. Detects auto-mode risks.",
    badge: "A-F Grade",
  },
  {
    name: "SHIELD",
    title: "Output Scanner",
    desc: "100+ API key formats detected in <2ms. PII, base64-encoded secrets, entropy analysis. Catches leaks before they leave.",
    badge: "<2ms",
  },
  {
    name: "VAULT",
    title: "Credential Proxy",
    desc: "AES-256-GCM encrypted storage. Agents use APIs through the proxy — never see raw keys. Domain-scoped policies.",
    badge: "AES-256",
  },
  {
    name: "RED TEAM",
    title: "Adversarial Testing",
    desc: "16 attacks across 6 categories validate our detection engine. Self-testing — all detection logic is ours, no third-party black boxes.",
    badge: "16/16",
  },
];

const ECOSYSTEMS = [
  { name: "OpenClaw", path: "~/.openclaw/skills/" },
  { name: "Hermes Agent", path: "~/.hermes/skills/" },
  { name: "Claude Code", path: "~/.claude/skills/" },
  { name: "MCP Servers", path: "Client configs" },
];

export default function LandingPage() {
  return (
    <div className="space-y-16 pb-16 -mt-6">
      {/* Hero */}
      <section className="pt-16 pb-8 text-center">
        <div className="flex justify-center mb-6">
          <Image src="/logo.png" alt="AgentShield" width={80} height={80} className="rounded-2xl" />
        </div>
        <h1 className="text-4xl md:text-5xl font-bold tracking-tight mb-4">
          Agent<span className="text-[#00ff41]">Shield</span>
        </h1>
        <p className="text-xl text-muted-foreground max-w-2xl mx-auto mb-2">
          The Guardian Agent That Watches the Watchers
        </p>
        <p className="text-sm text-muted-foreground max-w-xl mx-auto mb-8">
          5-layer AI agent security platform. Scans skills, audits configs, catches leaked secrets,
          proxies credentials, and proves it all works with built-in adversarial testing.
        </p>
        <div className="flex flex-wrap justify-center gap-3 mb-8">
          <Link href="/dashboard">
            <Button className="bg-[#00ff41] text-black hover:bg-[#00cc33] font-medium px-6">
              Launch Dashboard
            </Button>
          </Link>
          <Link href="/scan">
            <Button variant="outline" className="px-6">
              Scan a Skill
            </Button>
          </Link>
          <Link href="/redteam">
            <Button variant="outline" className="text-red-400 border-red-500/30 hover:bg-red-500/10 px-6">
              Red Team
            </Button>
          </Link>
        </div>
        <div className="flex flex-wrap justify-center gap-2">
          <Badge variant="outline">OWASP Agentic Top 10</Badge>
          <Badge variant="outline">Gemini AI</Badge>
          <Badge variant="outline">MCP Server</Badge>
          <Badge variant="outline">Vultr</Badge>
          <Badge variant="outline">MIT License</Badge>
        </div>
      </section>

      {/* Problem stats */}
      <section>
        <h2 className="text-sm font-medium text-muted-foreground text-center mb-6 uppercase tracking-wider">
          The Problem
        </h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {STATS.map((s) => (
            <Card key={s.label}>
              <CardContent className="pt-6 text-center">
                <div className={`text-2xl md:text-3xl font-bold font-mono ${s.color}`}>{s.value}</div>
                <p className="text-xs text-muted-foreground mt-1">{s.label}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>

      {/* 5 Layers */}
      <section>
        <h2 className="text-sm font-medium text-muted-foreground text-center mb-6 uppercase tracking-wider">
          5 Security Layers — One Tool
        </h2>
        <div className="space-y-3">
          {LAYERS.map((layer, i) => (
            <Card key={layer.name} className="overflow-hidden">
              <CardContent className="pt-6">
                <div className="flex items-start gap-4">
                  <div className="w-12 h-12 rounded-lg bg-[#00ff41]/5 border border-[#00ff41]/20 flex items-center justify-center shrink-0">
                    <span className="text-[#00ff41] font-bold text-xs font-mono">{i + 1}</span>
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="font-bold font-mono text-[#00ff41]">{layer.name}</span>
                      <span className="text-sm font-medium">{layer.title}</span>
                      <Badge variant="outline" className="text-xs ml-auto shrink-0">{layer.badge}</Badge>
                    </div>
                    <p className="text-sm text-muted-foreground">{layer.desc}</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>

      {/* Multi-ecosystem */}
      <section>
        <h2 className="text-sm font-medium text-muted-foreground text-center mb-6 uppercase tracking-wider">
          One Scanner — Every Ecosystem
        </h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          {ECOSYSTEMS.map((e) => (
            <Card key={e.name}>
              <CardContent className="pt-6 text-center">
                <div className="font-medium text-sm">{e.name}</div>
                <code className="text-xs text-muted-foreground">{e.path}</code>
              </CardContent>
            </Card>
          ))}
        </div>
        <p className="text-xs text-muted-foreground text-center mt-3">
          All three use the same SKILL.md format. One unified parser covers them all.
        </p>
      </section>

      {/* How to use */}
      <section>
        <h2 className="text-sm font-medium text-muted-foreground text-center mb-6 uppercase tracking-wider">
          4 Ways to Use
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          <Card>
            <CardContent className="pt-6">
              <div className="font-medium text-sm mb-1">MCP Server</div>
              <p className="text-xs text-muted-foreground mb-2">Runs inside Claude Code, Cursor, VS Code. 6 tools, agent calls them automatically.</p>
              <code className="text-xs text-[#00ff41] bg-[#00ff41]/5 px-2 py-1 rounded block font-mono">
                python -m backend.mcp_server
              </code>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <div className="font-medium text-sm mb-1">CLI Tool</div>
              <p className="text-xs text-muted-foreground mb-2">One command to know if you are safe.</p>
              <code className="text-xs text-[#00ff41] bg-[#00ff41]/5 px-2 py-1 rounded block font-mono">
                python -m backend.cli scan ~/.openclaw/skills/
              </code>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <div className="font-medium text-sm mb-1">Web Dashboard</div>
              <p className="text-xs text-muted-foreground mb-2">Visual security posture. 5 pages: Dashboard, Scan, Posture, Vault, Red Team.</p>
              <code className="text-xs text-[#00ff41] bg-[#00ff41]/5 px-2 py-1 rounded block font-mono">
                docker compose up
              </code>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <div className="font-medium text-sm mb-1">Claude Code Skill</div>
              <p className="text-xs text-muted-foreground mb-2">Type /security-review to audit your project from inside Claude Code.</p>
              <code className="text-xs text-[#00ff41] bg-[#00ff41]/5 px-2 py-1 rounded block font-mono">
                /security-review
              </code>
            </CardContent>
          </Card>
        </div>
      </section>

      {/* CTA */}
      <section className="text-center">
        <Card className="border-[#00ff41]/20 bg-[#00ff41]/5">
          <CardContent className="pt-8 pb-8">
            <p className="font-mono text-[#00ff41] text-sm mb-2">All detection logic is ours. No third-party black boxes.</p>
            <p className="text-2xl font-bold mb-4">
              33 OWASP rules. 100+ key formats. 16 red team attacks. 100% detection.
            </p>
            <div className="flex flex-wrap justify-center gap-3">
              <Link href="/dashboard">
                <Button className="bg-[#00ff41] text-black hover:bg-[#00cc33] font-medium px-6">
                  Launch Dashboard
                </Button>
              </Link>
              <Link href="/redteam">
                <Button variant="outline" className="text-red-400 border-red-500/30 hover:bg-red-500/10 px-6">
                  Launch All 16 Attacks
                </Button>
              </Link>
            </div>
          </CardContent>
        </Card>
      </section>
    </div>
  );
}
