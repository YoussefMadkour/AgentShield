"use client";

import { useEffect, useState, useRef } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Separator } from "@/components/ui/separator";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001";

type Attack = {
  id: string;
  category: string;
  name: string;
  severity: string;
  description: string;
  test_layer: string;
};

type AttackResult = {
  attack_id: string;
  attack_name: string;
  category: string;
  severity: string;
  detected: boolean;
  risk_score: number;
  findings_count: number;
  findings: Array<{
    rule_id: string;
    name: string;
    severity: string;
    description: string;
    matched_text?: string;
  }>;
  detection_rate: number;
};

type RunAllResult = {
  total_attacks: number;
  caught: number;
  missed: number;
  overall_detection_rate: number;
  results: Array<{
    attack_id: string;
    name: string;
    category: string;
    severity: string;
    detected: boolean;
    findings_count: number;
    detection_rate: number;
  }>;
};

function SeverityBadge({ severity }: { severity: string }) {
  const styles: Record<string, string> = {
    critical: "bg-red-500/10 text-red-400 border-red-500/30",
    high: "bg-orange-500/10 text-orange-400 border-orange-500/30",
    medium: "bg-yellow-500/10 text-yellow-400 border-yellow-500/30",
    low: "bg-blue-500/10 text-blue-400 border-blue-500/30",
  };
  return <Badge className={styles[severity] || ""}>{severity.toUpperCase()}</Badge>;
}

function DetectionBadge({ detected }: { detected: boolean }) {
  return detected ? (
    <Badge className="bg-[#00ff41]/10 text-[#00ff41] border-[#00ff41]/30 font-mono">CAUGHT</Badge>
  ) : (
    <Badge variant="destructive" className="font-mono">MISSED</Badge>
  );
}

export default function RedTeamPage() {
  const [attacks, setAttacks] = useState<Attack[]>([]);
  const [categories, setCategories] = useState<Record<string, { name: string; description: string }>>({});
  const [runAllResult, setRunAllResult] = useState<RunAllResult | null>(null);
  const [singleResult, setSingleResult] = useState<AttackResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [runningAll, setRunningAll] = useState(false);
  const [error, setError] = useState("");
  const singleResultRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    fetch(`${API}/api/redteam/attacks`)
      .then((r) => r.json())
      .then((data) => {
        setAttacks(data.attacks);
        setCategories(data.categories);
      })
      .catch(() => setError("Cannot connect to backend"));
  }, []);

  async function handleRunAll() {
    setRunningAll(true);
    setRunAllResult(null);
    setSingleResult(null);
    setError("");
    try {
      const res = await fetch(`${API}/api/redteam/run-all`, { method: "POST" });
      setRunAllResult(await res.json());
    } catch {
      setError("Failed to run attacks");
    } finally {
      setRunningAll(false);
    }
  }

  async function handleRunSingle(attackId: string) {
    setLoading(true);
    setSingleResult(null);
    setError("");
    try {
      const res = await fetch(`${API}/api/redteam/run/${attackId}`, { method: "POST" });
      if (!res.ok) {
        setError(`Attack failed: ${res.status} ${res.statusText}`);
        return;
      }
      const data = await res.json();
      setSingleResult(data);
      setTimeout(() => {
        singleResultRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
      }, 100);
    } catch {
      setError("Failed to run attack");
    } finally {
      setLoading(false);
    }
  }

  const grouped: Record<string, Attack[]> = {};
  for (const a of attacks) {
    if (!grouped[a.category]) grouped[a.category] = [];
    grouped[a.category].push(a);
  }

  return (
    <div className="space-y-6">
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-2xl font-bold">Red Team Simulator</h1>
          <p className="text-muted-foreground text-sm">
            Fire adversarial attacks at AgentShield and verify detection. All detection logic is ours — no third-party black boxes.
          </p>
        </div>
        <Button
          onClick={handleRunAll}
          disabled={runningAll}
          className="bg-red-500 text-white hover:bg-red-600 font-medium"
        >
          {runningAll ? "Running 16 attacks..." : "Launch All Attacks"}
        </Button>
      </div>

      {error && (
        <Card className="border-red-500/30">
          <CardContent className="pt-6">
            <p className="text-red-400 text-sm">{error}</p>
          </CardContent>
        </Card>
      )}

      {/* Run-all results */}
      {runAllResult && (
        <Card className="border-[#00ff41]/30">
          <CardHeader>
            <CardTitle className="text-lg flex items-center gap-3">
              Detection Results
              <span className="text-[#00ff41] font-mono text-2xl font-bold">
                {Math.round(runAllResult.overall_detection_rate * 100)}%
              </span>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-3 gap-4">
              <div className="text-center">
                <div className="text-3xl font-bold font-mono text-[#00ff41]">{runAllResult.caught}</div>
                <div className="text-xs text-muted-foreground">Caught</div>
              </div>
              <div className="text-center">
                <div className="text-3xl font-bold font-mono text-red-400">{runAllResult.missed}</div>
                <div className="text-xs text-muted-foreground">Missed</div>
              </div>
              <div className="text-center">
                <div className="text-3xl font-bold font-mono">{runAllResult.total_attacks}</div>
                <div className="text-xs text-muted-foreground">Total</div>
              </div>
            </div>

            <Progress
              value={runAllResult.overall_detection_rate * 100}
              className="h-3 [&>div]:bg-[#00ff41]"
            />

            <Separator />

            <ScrollArea className="max-h-[400px]">
              <div className="space-y-1.5">
                {runAllResult.results.map((r) => (
                  <div
                    key={r.attack_id}
                    className="flex items-center justify-between p-2.5 rounded-lg bg-muted/30 border border-border/50"
                  >
                    <div className="flex items-center gap-2 min-w-0">
                      <DetectionBadge detected={r.detected} />
                      <SeverityBadge severity={r.severity} />
                      <span className="text-sm truncate">{r.name}</span>
                    </div>
                    <span className="text-xs text-muted-foreground font-mono shrink-0 ml-2">
                      {r.findings_count} findings
                    </span>
                  </div>
                ))}
              </div>
            </ScrollArea>
          </CardContent>
        </Card>
      )}

      {/* Single attack result */}
      {singleResult && (
        <Card ref={singleResultRef} className={singleResult.detected ? "border-[#00ff41]/30" : "border-red-500/30"}>
          <CardHeader>
            <div className="flex items-center gap-2">
              <CardTitle className="text-sm">{singleResult.attack_name}</CardTitle>
              <DetectionBadge detected={singleResult.detected} />
              <SeverityBadge severity={singleResult.severity} />
            </div>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="flex gap-4 text-sm">
              <div>
                <span className="text-muted-foreground">Risk Score: </span>
                <span className="font-mono font-bold">{singleResult.risk_score}/100</span>
              </div>
              <div>
                <span className="text-muted-foreground">Findings: </span>
                <span className="font-mono font-bold">{singleResult.findings_count}</span>
              </div>
              <div>
                <span className="text-muted-foreground">Detection Rate: </span>
                <span className="font-mono font-bold">{Math.round(singleResult.detection_rate * 100)}%</span>
              </div>
            </div>

            {singleResult.findings.length > 0 && (
              <div className="space-y-1.5">
                {singleResult.findings.map((f, i) => (
                  <div key={i} className="p-2 rounded bg-muted/30 text-sm">
                    <div className="flex items-center gap-2">
                      <Badge variant="outline" className="text-xs font-mono">{f.rule_id}</Badge>
                      <SeverityBadge severity={f.severity} />
                      <span>{f.name}</span>
                    </div>
                    {f.matched_text && (
                      <code className="text-xs text-orange-300 bg-orange-500/5 px-1 py-0.5 rounded mt-1 inline-block font-mono">
                        {f.matched_text}
                      </code>
                    )}
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {/* Attack catalog */}
      {Object.entries(grouped).map(([category, categoryAttacks]) => (
        <Card key={category}>
          <CardHeader>
            <CardTitle className="text-sm font-medium flex items-center gap-2">
              {categories[category]?.name || category}
              <Badge variant="outline">{categoryAttacks.length}</Badge>
            </CardTitle>
            <p className="text-xs text-muted-foreground">{categories[category]?.description}</p>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              {categoryAttacks.map((a) => {
                const result = runAllResult?.results.find((r) => r.attack_id === a.id);
                return (
                  <div
                    key={a.id}
                    className="flex items-center justify-between p-3 rounded-lg bg-muted/30 border border-border/50"
                  >
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2">
                        <SeverityBadge severity={a.severity} />
                        <span className="text-sm font-medium">{a.name}</span>
                        {result && <DetectionBadge detected={result.detected} />}
                      </div>
                      <p className="text-xs text-muted-foreground mt-0.5 truncate">{a.description}</p>
                      <Badge variant="outline" className="text-xs mt-1">
                        Layer: {a.test_layer.toUpperCase()}
                      </Badge>
                    </div>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => handleRunSingle(a.id)}
                      disabled={loading}
                      className="ml-2 shrink-0"
                    >
                      Fire
                    </Button>
                  </div>
                );
              })}
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
