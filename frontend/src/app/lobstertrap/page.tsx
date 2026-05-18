"use client";

import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Separator } from "@/components/ui/separator";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001";

export default function LobsterTrapPage() {
  const [yamlContent, setYamlContent] = useState<string | null>(null);
  const [rulesCount, setRulesCount] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [copied, setCopied] = useState(false);

  async function generatePolicy() {
    setLoading(true);
    setError("");
    try {
      const res = await fetch(`${API}/api/lobstertrap/generate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          policy_name: "agentshield-security",
          min_severity: "low",
          include_filesystem: true,
          include_network: true,
          include_rate_limits: true,
        }),
      });
      if (!res.ok) throw new Error(`${res.status}`);
      const data = await res.json();
      setYamlContent(data.yaml_content);
      setRulesCount(data.rules_count);
    } catch {
      setError("Failed to generate policy");
    } finally {
      setLoading(false);
    }
  }

  function copyToClipboard() {
    if (yamlContent) {
      navigator.clipboard.writeText(yamlContent);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  }

  return (
    <div className="space-y-6 max-w-5xl mx-auto">
      {/* Header */}
      <div>
        <div className="flex items-center gap-3">
          <h1 className="text-2xl font-bold tracking-tight">Lobster Trap Integration</h1>
          <Badge className="bg-orange-500/10 text-orange-400 border-orange-500/30">Veea</Badge>
        </div>
        <p className="text-sm text-muted-foreground mt-1">
          Export AgentShield rules as Lobster Trap YAML policies for runtime enforcement
        </p>
      </div>

      {/* Architecture diagram */}
      <Card>
        <CardHeader>
          <CardTitle className="text-sm font-medium">How It Works</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-between gap-4 text-center text-sm">
            <div className="flex-1 p-4 rounded-lg bg-[#00ff41]/5 border border-[#00ff41]/20">
              <div className="text-[#00ff41] font-bold mb-1">AgentShield</div>
              <div className="text-xs text-muted-foreground">Install-time scanning</div>
              <div className="text-xs text-muted-foreground">Config auditing</div>
              <div className="text-xs text-muted-foreground">Output scanning</div>
            </div>
            <div className="text-2xl text-muted-foreground">+</div>
            <div className="flex-1 p-4 rounded-lg bg-orange-500/5 border border-orange-500/20">
              <div className="text-orange-400 font-bold mb-1">Lobster Trap</div>
              <div className="text-xs text-muted-foreground">Runtime DPI proxy</div>
              <div className="text-xs text-muted-foreground">Prompt inspection</div>
              <div className="text-xs text-muted-foreground">Policy enforcement</div>
            </div>
            <div className="text-2xl text-muted-foreground">=</div>
            <div className="flex-1 p-4 rounded-lg bg-blue-500/5 border border-blue-500/20">
              <div className="text-blue-400 font-bold mb-1">Full Lifecycle</div>
              <div className="text-xs text-muted-foreground">Scan before install</div>
              <div className="text-xs text-muted-foreground">Enforce at runtime</div>
              <div className="text-xs text-muted-foreground">Audit everything</div>
            </div>
          </div>

          <Separator className="my-4" />

          <div className="text-xs text-muted-foreground space-y-1">
            <p><span className="text-[#00ff41] font-mono">GATE</span> scans skills before they activate → generates policy rules</p>
            <p><span className="text-orange-400 font-mono">Lobster Trap</span> enforces those rules at runtime on every prompt/response</p>
            <p><span className="text-blue-400 font-mono">Together</span> — no malicious skill installs AND no runtime prompt injection</p>
          </div>
        </CardContent>
      </Card>

      {/* Generate button */}
      <div className="flex items-center gap-4">
        <Button
          onClick={generatePolicy}
          disabled={loading}
          className="bg-orange-500 hover:bg-orange-600 text-white"
        >
          {loading ? "Generating..." : "Generate Lobster Trap Policy"}
        </Button>
        {rulesCount > 0 && (
          <span className="text-sm text-muted-foreground">
            {rulesCount} rules exported from AgentShield threat database
          </span>
        )}
      </div>

      {error && (
        <Card className="border-red-500/30">
          <CardContent className="py-3 text-red-400 text-sm">{error}</CardContent>
        </Card>
      )}

      {/* Generated YAML */}
      {yamlContent && (
        <Card className="bg-[#0a0a0a] border-zinc-800">
          <CardHeader className="flex flex-row items-center justify-between">
            <div className="flex items-center gap-2">
              <CardTitle className="text-sm font-medium">Generated Policy</CardTitle>
              <Badge variant="outline" className="text-xs font-mono">policy.yaml</Badge>
            </div>
            <Button size="sm" variant="outline" onClick={copyToClipboard}>
              {copied ? "Copied!" : "Copy YAML"}
            </Button>
          </CardHeader>
          <CardContent>
            <ScrollArea className="max-h-[500px]">
              <pre className="font-mono text-xs text-zinc-300 whitespace-pre-wrap">{yamlContent}</pre>
            </ScrollArea>
          </CardContent>
        </Card>
      )}

      {/* Setup guide */}
      <Card>
        <CardHeader>
          <CardTitle className="text-sm font-medium">Quick Setup</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3 text-sm">
          <div className="flex gap-3">
            <Badge className="bg-zinc-800 text-zinc-300 shrink-0">1</Badge>
            <div>
              <div className="font-medium">Generate policy above</div>
              <div className="text-xs text-muted-foreground">AgentShield exports its 33+ threat rules as Lobster Trap conditions</div>
            </div>
          </div>
          <div className="flex gap-3">
            <Badge className="bg-zinc-800 text-zinc-300 shrink-0">2</Badge>
            <div>
              <div className="font-medium">Save as <code className="text-orange-400">policy.yaml</code></div>
              <div className="text-xs text-muted-foreground">Copy the YAML and save it alongside the Lobster Trap binary</div>
            </div>
          </div>
          <div className="flex gap-3">
            <Badge className="bg-zinc-800 text-zinc-300 shrink-0">3</Badge>
            <div>
              <div className="font-medium">Run Lobster Trap</div>
              <code className="text-xs text-orange-400 bg-orange-500/5 px-2 py-1 rounded block mt-1">
                ./lobstertrap serve --backend http://localhost:11434 --policy policy.yaml
              </code>
            </div>
          </div>
          <div className="flex gap-3">
            <Badge className="bg-zinc-800 text-zinc-300 shrink-0">4</Badge>
            <div>
              <div className="font-medium">Point agents at the proxy</div>
              <div className="text-xs text-muted-foreground">
                Agents connect to <code className="text-orange-400">localhost:8080</code> instead of the LLM directly.
                Lobster Trap inspects every prompt and response using AgentShield&apos;s rules.
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
