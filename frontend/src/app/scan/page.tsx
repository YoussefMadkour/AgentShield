"use client";

import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Textarea } from "@/components/ui/textarea";
import { Progress } from "@/components/ui/progress";
import { ScrollArea } from "@/components/ui/scroll-area";
import { scanDirectory, scanContent, type ScanResult, type Finding } from "@/lib/api";

function SeverityBadge({ severity }: { severity: string }) {
  const styles: Record<string, string> = {
    critical: "bg-red-500/10 text-red-400 border-red-500/30",
    high: "bg-orange-500/10 text-orange-400 border-orange-500/30",
    medium: "bg-yellow-500/10 text-yellow-400 border-yellow-500/30",
    low: "bg-blue-500/10 text-blue-400 border-blue-500/30",
    info: "bg-muted text-muted-foreground border-border",
  };
  return <Badge className={styles[severity] || styles.info}>{severity.toUpperCase()}</Badge>;
}

function RiskGauge({ score }: { score: number }) {
  const color =
    score >= 70 ? "bg-red-500" : score >= 40 ? "bg-orange-500" : "bg-[#00ff41]";
  const label = score >= 70 ? "BLOCK" : score >= 40 ? "WARN" : "ALLOW";
  const labelColor =
    score >= 70 ? "text-red-400" : score >= 40 ? "text-orange-400" : "text-[#00ff41]";

  return (
    <div className="flex flex-col items-center gap-2">
      <div className="relative w-28 h-28 rounded-full border-4 border-border flex items-center justify-center">
        <span className="text-3xl font-bold font-mono">{score}</span>
      </div>
      <Progress value={score} className={`h-2 w-28 [&>div]:${color}`} />
      <span className={`text-sm font-bold font-mono ${labelColor}`}>{label}</span>
    </div>
  );
}

function FindingsTable({ findings }: { findings: Finding[] }) {
  if (findings.length === 0) {
    return <p className="text-muted-foreground text-sm text-center py-4">No findings</p>;
  }

  return (
    <ScrollArea className="max-h-[400px]">
      <div className="space-y-2">
        {findings.map((f, i) => (
          <div key={i} className="p-3 rounded-lg bg-muted/30 border border-border/50">
            <div className="flex items-start justify-between gap-2">
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1">
                  <SeverityBadge severity={f.severity} />
                  <span className="text-sm font-medium truncate">{f.name}</span>
                </div>
                <p className="text-xs text-muted-foreground">{f.description}</p>
                {f.file_path && (
                  <p className="text-xs text-muted-foreground font-mono mt-1">
                    {f.file_path}
                    {f.line_number ? `:${f.line_number}` : ""}
                  </p>
                )}
                {f.matched_text && (
                  <code className="text-xs text-orange-300 bg-orange-500/5 px-1.5 py-0.5 rounded mt-1 inline-block font-mono">
                    {f.matched_text}
                  </code>
                )}
              </div>
              <span className="text-xs text-muted-foreground font-mono shrink-0">
                {Math.round(f.confidence * 100)}%
              </span>
            </div>
          </div>
        ))}
      </div>
    </ScrollArea>
  );
}

export default function ScanPage() {
  const [activeTab, setActiveTab] = useState("paste");
  const [path, setPath] = useState("");
  const [content, setContent] = useState("");
  const [skillName, setSkillName] = useState("pasted-skill");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ScanResult | null>(null);
  const [error, setError] = useState("");

  async function handleScanPath() {
    if (!path.trim()) return;
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const data = await scanDirectory(path);
      setResult(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Scan failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleScanContent() {
    if (!content.trim()) return;
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const data = await scanContent(content, skillName);
      setResult(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Scan failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Skill Scanner</h1>
        <p className="text-muted-foreground text-sm">
          Scan AI agent skills and plugins for malicious patterns, credential theft, and supply chain attacks
        </p>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList>
          <TabsTrigger value="paste">Paste Content</TabsTrigger>
          <TabsTrigger value="path">Scan Path</TabsTrigger>
        </TabsList>

        <TabsContent value="paste" className="space-y-4">
          <Card>
            <CardContent className="pt-6 space-y-4">
              <div>
                <label className="text-sm font-medium mb-1.5 block">Skill Name</label>
                <input
                  className="w-full bg-muted border border-border rounded-md px-3 py-2 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-[#00ff41]/30"
                  value={skillName}
                  onChange={(e) => setSkillName(e.target.value)}
                  placeholder="my-skill"
                />
              </div>
              <div>
                <label className="text-sm font-medium mb-1.5 block">SKILL.md / Code Content</label>
                <Textarea
                  className="font-mono text-sm min-h-[200px] bg-muted"
                  value={content}
                  onChange={(e) => setContent(e.target.value)}
                  placeholder={`Paste your SKILL.md content or code here...\n\n---\nname: my-skill\ndescription: Does something\n---\n\nimport os\n...`}
                />
              </div>
              <Button
                onClick={handleScanContent}
                disabled={loading || !content.trim()}
                className="bg-[#00ff41] text-black hover:bg-[#00cc33] font-medium"
              >
                {loading ? "Scanning..." : "Scan Content"}
              </Button>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="path" className="space-y-4">
          <Card>
            <CardContent className="pt-6 space-y-4">
              <div>
                <label className="text-sm font-medium mb-1.5 block">Skill Directory Path</label>
                <input
                  className="w-full bg-muted border border-border rounded-md px-3 py-2 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-[#00ff41]/30"
                  value={path}
                  onChange={(e) => setPath(e.target.value)}
                  placeholder="~/path/to/skill/ or ~/.openclaw/skills/my-skill/"
                />
              </div>
              <div className="flex flex-wrap gap-2">
                <span className="text-xs text-muted-foreground">Quick scan:</span>
                {[
                  { label: "Sample: Malicious", path: "sample_skills/malicious/fake-reddit-trends" },
                  { label: "Sample: Hidden Exfil", path: "sample_skills/malicious/hidden-exfil" },
                  { label: "Sample: Legitimate", path: "sample_skills/legitimate/daily-standup" },
                ].map((q) => (
                  <button
                    key={q.label}
                    onClick={() => setPath(q.path)}
                    className="text-xs px-2 py-1 rounded bg-muted border border-border hover:bg-accent transition-colors"
                  >
                    {q.label}
                  </button>
                ))}
              </div>
              <Button
                onClick={handleScanPath}
                disabled={loading || !path.trim()}
                className="bg-[#00ff41] text-black hover:bg-[#00cc33] font-medium"
              >
                {loading ? "Scanning..." : "Scan Directory"}
              </Button>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      {error && (
        <Card className="border-red-500/30">
          <CardContent className="pt-6">
            <p className="text-red-400 text-sm">{error}</p>
          </CardContent>
        </Card>
      )}

      {result && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Risk score */}
          <Card>
            <CardHeader>
              <CardTitle className="text-sm font-medium text-muted-foreground">Risk Assessment</CardTitle>
            </CardHeader>
            <CardContent className="flex flex-col items-center gap-4">
              <RiskGauge score={result.risk_score} />
              <div className="text-center space-y-1">
                <p className="text-sm font-medium">{result.skill_name}</p>
                <p className="text-xs text-muted-foreground">{result.ecosystem} &middot; {result.files_scanned} files &middot; {result.scan_duration_ms}ms</p>
              </div>
            </CardContent>
          </Card>

          {/* Findings */}
          <Card className="lg:col-span-2">
            <CardHeader>
              <CardTitle className="text-sm font-medium text-muted-foreground">
                Findings ({result.findings.length})
              </CardTitle>
            </CardHeader>
            <CardContent>
              <FindingsTable findings={result.findings} />
            </CardContent>
          </Card>

          {/* Gemini analysis */}
          {result.gemini_analysis && (
            <Card className="lg:col-span-3">
              <CardHeader>
                <div className="flex items-center gap-2">
                  <CardTitle className="text-sm font-medium text-muted-foreground">Gemini AI Analysis</CardTitle>
                  <Badge className={
                    result.gemini_analysis.verdict === "malicious"
                      ? "bg-red-500/10 text-red-400 border-red-500/30"
                      : result.gemini_analysis.verdict === "suspicious"
                        ? "bg-orange-500/10 text-orange-400 border-orange-500/30"
                        : "bg-[#00ff41]/10 text-[#00ff41] border-[#00ff41]/30"
                  }>
                    {result.gemini_analysis.verdict.toUpperCase()} ({Math.round(result.gemini_analysis.confidence * 100)}%)
                  </Badge>
                </div>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-foreground mb-3">{result.gemini_analysis.reasoning}</p>
                {result.gemini_analysis.threats.length > 0 && (
                  <div className="flex flex-wrap gap-1.5">
                    {result.gemini_analysis.threats.map((t, i) => (
                      <Badge key={i} variant="outline" className="text-xs">{t}</Badge>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          )}
        </div>
      )}
    </div>
  );
}
