const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001";

export async function fetchDashboardStats() {
  const res = await fetch(`${API_BASE}/api/dashboard/stats`);
  if (!res.ok) throw new Error("Failed to fetch dashboard stats");
  return res.json();
}

export async function scanDirectory(path: string) {
  const res = await fetch(`${API_BASE}/api/scan/directory`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ path }),
  });
  if (!res.ok) throw new Error("Scan failed");
  return res.json();
}

export async function scanContent(content: string, skillName = "pasted-skill", ecosystem = "unknown") {
  const res = await fetch(`${API_BASE}/api/scan/content`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ content, skill_name: skillName, ecosystem }),
  });
  if (!res.ok) throw new Error("Scan failed");
  return res.json();
}

export async function fetchScanHistory(limit = 20) {
  const res = await fetch(`${API_BASE}/api/scan/history?limit=${limit}`);
  if (!res.ok) throw new Error("Failed to fetch scan history");
  return res.json();
}

export async function runPostureAudit(workspacePath = ".") {
  const res = await fetch(`${API_BASE}/api/posture/audit`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ workspace_path: workspacePath, scan_home: true }),
  });
  if (!res.ok) throw new Error("Posture audit failed");
  return res.json();
}

export async function fetchLatestPosture() {
  const res = await fetch(`${API_BASE}/api/posture/latest`);
  if (!res.ok) return null;
  return res.json();
}

export async function checkOutput(text: string) {
  const res = await fetch(`${API_BASE}/api/shield/check`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });
  if (!res.ok) throw new Error("Shield check failed");
  return res.json();
}

export type Finding = {
  rule_id: string;
  name: string;
  severity: "critical" | "high" | "medium" | "low" | "info";
  description: string;
  file_path?: string;
  line_number?: number;
  matched_text?: string;
  confidence: number;
};

export type ScanResult = {
  skill_name: string;
  skill_path: string;
  ecosystem: string;
  risk_score: number;
  recommendation: string;
  findings: Finding[];
  gemini_analysis?: {
    verdict: string;
    confidence: number;
    reasoning: string;
    threats: string[];
  };
  files_scanned: number;
  scan_duration_ms: number;
  scanned_at: string;
};

export type PostureFinding = {
  category: string;
  name: string;
  severity: "critical" | "high" | "medium" | "low" | "info";
  description: string;
  file_path?: string;
  line_number?: number;
  remediation: string;
  current_value?: string;
};

export type PostureReport = {
  grade: string;
  score: number;
  summary: string;
  findings: PostureFinding[];
  ecosystems_checked: string[];
  scanned_at: string;
};
