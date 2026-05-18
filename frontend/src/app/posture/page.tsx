"use client";

import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Separator } from "@/components/ui/separator";
import { runPostureAudit, type PostureReport, type PostureFinding } from "@/lib/api";

function GradeDisplay({ grade, large }: { grade: string; large?: boolean }) {
  const colors: Record<string, string> = {
    A: "text-[#00ff41] border-[#00ff41]/30 bg-[#00ff41]/5",
    B: "text-[#7fff00] border-[#7fff00]/30 bg-[#7fff00]/5",
    C: "text-yellow-400 border-yellow-400/30 bg-yellow-400/5",
    D: "text-orange-400 border-orange-400/30 bg-orange-400/5",
    F: "text-red-500 border-red-500/30 bg-red-500/5",
  };
  const size = large ? "w-24 h-24 text-4xl" : "w-16 h-16 text-2xl";
  return (
    <div className={`${size} rounded-xl border-2 flex items-center justify-center font-bold font-mono ${colors[grade] || "text-muted-foreground border-border bg-muted"}`}>
      {grade}
    </div>
  );
}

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

function CategoryIcon({ category }: { category: string }) {
  const icons: Record<string, string> = {
    secrets: "\u{1F511}",
    permissions: "\u{1F512}",
    configuration: "\u{2699}",
    mcp: "\u{1F50C}",
  };
  return <span className="text-base">{icons[category] || "\u{1F50D}"}</span>;
}

export default function PosturePage() {
  const [loading, setLoading] = useState(false);
  const [report, setReport] = useState<PostureReport | null>(null);
  const [error, setError] = useState("");
  const [expandedIdx, setExpandedIdx] = useState<Set<number>>(new Set());

  async function handleAudit() {
    setLoading(true);
    setError("");
    try {
      const data = await runPostureAudit(".");
      setReport(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Audit failed");
    } finally {
      setLoading(false);
    }
  }

  function toggleExpand(idx: number) {
    setExpandedIdx((prev) => {
      const next = new Set(prev);
      if (next.has(idx)) next.delete(idx);
      else next.add(idx);
      return next;
    });
  }

  // Group findings by category
  const grouped: Record<string, PostureFinding[]> = {};
  if (report) {
    for (const f of report.findings) {
      if (!grouped[f.category]) grouped[f.category] = [];
      grouped[f.category].push(f);
    }
  }

  const critCount = report?.findings.filter((f) => f.severity === "critical").length || 0;
  const highCount = report?.findings.filter((f) => f.severity === "high").length || 0;
  const medCount = report?.findings.filter((f) => f.severity === "medium").length || 0;

  return (
    <div className="space-y-6">
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-2xl font-bold">Posture Audit</h1>
          <p className="text-muted-foreground text-sm">
            Audit your agent configuration, secrets, and permissions
          </p>
        </div>
        <Button
          onClick={handleAudit}
          disabled={loading}
          className="bg-[#00ff41] text-black hover:bg-[#00cc33] font-medium"
        >
          {loading ? "Auditing..." : "Run Audit"}
        </Button>
      </div>

      {error && (
        <Card className="border-red-500/30">
          <CardContent className="pt-6">
            <p className="text-red-400 text-sm">{error}</p>
          </CardContent>
        </Card>
      )}

      {!report && !loading && (
        <Card>
          <CardContent className="py-16 text-center">
            <div className="text-5xl mb-4 opacity-50">{"\u{1F6E1}"}</div>
            <p className="text-muted-foreground">
              Click &ldquo;Run Audit&rdquo; to scan your agent configurations, secrets, and permissions.
            </p>
            <p className="text-xs text-muted-foreground mt-2">
              Checks: ~/.openclaw, ~/.hermes, ~/.claude, ~/.ssh, ~/.aws, .env files, MCP configs
            </p>
          </CardContent>
        </Card>
      )}

      {loading && (
        <Card>
          <CardContent className="py-16 text-center">
            <div className="text-[#00ff41] font-mono animate-pulse text-lg">Scanning configurations...</div>
            <p className="text-xs text-muted-foreground mt-2">Checking secrets, permissions, and agent configs</p>
          </CardContent>
        </Card>
      )}

      {report && (
        <>
          {/* Summary */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <Card>
              <CardContent className="pt-6 flex flex-col items-center">
                <GradeDisplay grade={report.grade} large />
                <p className="text-xs text-muted-foreground mt-2">Security Grade</p>
              </CardContent>
            </Card>

            <Card>
              <CardContent className="pt-6 text-center">
                <div className="text-3xl font-bold font-mono text-red-400">{critCount}</div>
                <p className="text-xs text-muted-foreground mt-1">Critical</p>
              </CardContent>
            </Card>

            <Card>
              <CardContent className="pt-6 text-center">
                <div className="text-3xl font-bold font-mono text-orange-400">{highCount}</div>
                <p className="text-xs text-muted-foreground mt-1">High</p>
              </CardContent>
            </Card>

            <Card>
              <CardContent className="pt-6 text-center">
                <div className="text-3xl font-bold font-mono text-yellow-400">{medCount}</div>
                <p className="text-xs text-muted-foreground mt-1">Medium</p>
              </CardContent>
            </Card>
          </div>

          {/* Summary text */}
          <Card>
            <CardContent className="pt-6">
              <p className="text-sm">{report.summary}</p>
              {report.ecosystems_checked.length > 0 && (
                <div className="flex gap-1.5 mt-3">
                  <span className="text-xs text-muted-foreground">Checked:</span>
                  {report.ecosystems_checked.map((e) => (
                    <Badge key={e} variant="outline" className="text-xs">{e}</Badge>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>

          {/* Findings by category */}
          {Object.entries(grouped).map(([category, findings]) => (
            <Card key={category}>
              <CardHeader>
                <CardTitle className="text-sm font-medium flex items-center gap-2">
                  <CategoryIcon category={category} />
                  {category.charAt(0).toUpperCase() + category.slice(1)}
                  <Badge variant="outline" className="ml-auto">{findings.length}</Badge>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <ScrollArea className="max-h-[400px]">
                  <div className="space-y-2">
                    {findings.map((f, i) => {
                      const globalIdx = report.findings.indexOf(f);
                      const expanded = expandedIdx.has(globalIdx);
                      return (
                        <div
                          key={i}
                          className="p-3 rounded-lg bg-muted/30 border border-border/50 cursor-pointer hover:bg-muted/50 transition-colors"
                          onClick={() => toggleExpand(globalIdx)}
                        >
                          <div className="flex items-start justify-between gap-2">
                            <div className="flex items-center gap-2">
                              <SeverityBadge severity={f.severity} />
                              <span className="text-sm font-medium">{f.name}</span>
                            </div>
                            <span className="text-xs text-muted-foreground">{expanded ? "\u25B2" : "\u25BC"}</span>
                          </div>
                          <p className="text-xs text-muted-foreground mt-1">{f.description}</p>
                          {f.file_path && (
                            <p className="text-xs text-muted-foreground font-mono mt-1">{f.file_path}{f.line_number ? `:${f.line_number}` : ""}</p>
                          )}
                          {f.current_value && (
                            <code className="text-xs text-orange-300 bg-orange-500/5 px-1.5 py-0.5 rounded mt-1 inline-block font-mono">
                              {f.current_value}
                            </code>
                          )}
                          {expanded && (
                            <>
                              <Separator className="my-2" />
                              <div className="bg-[#00ff41]/5 border border-[#00ff41]/20 rounded p-2">
                                <p className="text-xs font-medium text-[#00ff41] mb-1">How to fix:</p>
                                <p className="text-xs text-foreground">{f.remediation}</p>
                              </div>
                            </>
                          )}
                        </div>
                      );
                    })}
                  </div>
                </ScrollArea>
              </CardContent>
            </Card>
          ))}
        </>
      )}
    </div>
  );
}
