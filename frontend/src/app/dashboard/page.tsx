"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { fetchDashboardStats } from "@/lib/api";

type Stats = {
  total_scans: number;
  threats_found: number;
  average_risk_score: number;
  posture_grade: string;
  posture_score: number;
  recent_scans: Array<{
    id: number;
    skill_name: string;
    ecosystem: string;
    risk_score: number;
    recommendation: string;
    scanned_at: string;
  }>;
};

function GradeDisplay({ grade }: { grade: string }) {
  const colors: Record<string, string> = {
    A: "text-[#00ff41] border-[#00ff41]/30 bg-[#00ff41]/5",
    B: "text-[#7fff00] border-[#7fff00]/30 bg-[#7fff00]/5",
    C: "text-yellow-400 border-yellow-400/30 bg-yellow-400/5",
    D: "text-orange-400 border-orange-400/30 bg-orange-400/5",
    F: "text-red-500 border-red-500/30 bg-red-500/5",
    "N/A": "text-muted-foreground border-border bg-muted",
  };
  return (
    <div className={`w-20 h-20 rounded-xl border-2 flex items-center justify-center ${colors[grade] || colors["N/A"]}`}>
      <span className="text-3xl font-bold font-mono">{grade}</span>
    </div>
  );
}

function RiskBadge({ score }: { score: number }) {
  if (score >= 70) return <Badge variant="destructive">BLOCK</Badge>;
  if (score >= 40) return <Badge className="bg-orange-500/10 text-orange-400 border-orange-500/30">WARN</Badge>;
  return <Badge className="bg-[#00ff41]/10 text-[#00ff41] border-[#00ff41]/30">ALLOW</Badge>;
}

export default function DashboardPage() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchDashboardStats()
      .then(setStats)
      .catch(() => setError("Cannot connect to AgentShield backend. Is it running on port 8000?"));
  }, []);

  if (error) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <Card className="max-w-md">
          <CardContent className="pt-6 text-center">
            <div className="text-4xl mb-4">&#x26A0;</div>
            <p className="text-muted-foreground">{error}</p>
            <p className="text-sm text-muted-foreground mt-2 font-mono">uvicorn backend.main:app --port 8000</p>
          </CardContent>
        </Card>
      </div>
    );
  }

  if (!stats) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-[#00ff41] font-mono animate-pulse">Connecting to AgentShield...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Security Dashboard</h1>
        <p className="text-muted-foreground text-sm">Guardian Agent overview of your AI agent security posture</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Posture Grade</CardTitle>
          </CardHeader>
          <CardContent>
            <GradeDisplay grade={stats.posture_grade} />
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Total Scans</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold font-mono">{stats.total_scans}</div>
            <p className="text-xs text-muted-foreground mt-1">Skills analyzed</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Threats Found</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold font-mono text-red-400">{stats.threats_found}</div>
            <p className="text-xs text-muted-foreground mt-1">Skills with risk score 40+</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Avg Risk Score</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold font-mono">{stats.average_risk_score}</div>
            <p className="text-xs text-muted-foreground mt-1">Across all scans</p>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Recent Scans</CardTitle>
        </CardHeader>
        <CardContent>
          {stats.recent_scans.length === 0 ? (
            <p className="text-muted-foreground text-sm py-8 text-center">
              No scans yet. Go to the Scan page to analyze a skill.
            </p>
          ) : (
            <div className="space-y-2">
              {stats.recent_scans.map((scan) => (
                <div
                  key={scan.id}
                  className="flex items-center justify-between p-3 rounded-lg bg-muted/50 border border-border/50"
                >
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-lg bg-card border border-border flex items-center justify-center">
                      <span className="font-mono text-sm font-bold">{scan.risk_score}</span>
                    </div>
                    <div>
                      <div className="font-medium text-sm">{scan.skill_name}</div>
                      <div className="text-xs text-muted-foreground">
                        {scan.ecosystem} &middot; {new Date(scan.scanned_at).toLocaleString()}
                      </div>
                    </div>
                  </div>
                  <RiskBadge score={scan.risk_score} />
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
