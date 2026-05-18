"use client";

import { useState, useRef, useEffect } from "react";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001";

type TerminalLine = { text: string; style: string };
type HistoryEntry = { command: string; lines: TerminalLine[]; typing?: boolean };

const PRESETS = [
  { label: "Scan Malicious Skill", command: "scan", args: "sample_skills/malicious/fake-reddit-trends" },
  { label: "Posture Audit", command: "posture", args: "" },
  { label: "Shield (Stripe Key)", command: "shield", args: "my stripe key is sk_test_EXAMPLE_DEMO_KEY_1234567890" },
];

const STYLE_MAP: Record<string, string> = {
  normal: "text-zinc-300",
  bold: "text-white font-bold",
  green: "text-[#00ff41]",
  red: "text-red-400",
  yellow: "text-yellow-400",
  cyan: "text-cyan-400",
};

export default function TerminalPage() {
  const [history, setHistory] = useState<HistoryEntry[]>([]);
  const [running, setRunning] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [history]);

  async function runCommand(command: string, args: string) {
    setRunning(true);

    // Show typing prompt
    const display = command === "shield"
      ? `python -m backend.cli ${command} "${args}"`
      : `python -m backend.cli ${command}${args ? " " + args : ""}`;
    setHistory((h) => [...h, { command: display, lines: [], typing: true }]);

    try {
      const res = await fetch(`${API}/api/terminal/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ command, args }),
      });
      if (!res.ok) throw new Error(`${res.status}`);
      const data = await res.json();
      setHistory((h) => {
        const updated = [...h];
        updated[updated.length - 1] = {
          command: display,
          lines: data.lines,
          typing: false,
        };
        return updated;
      });
    } catch {
      setHistory((h) => {
        const updated = [...h];
        updated[updated.length - 1] = {
          command: display,
          lines: [{ text: "Error: command failed", style: "red" }],
          typing: false,
        };
        return updated;
      });
    } finally {
      setRunning(false);
    }
  }

  return (
    <div className="space-y-4 max-w-5xl mx-auto">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">CLI Terminal</h1>
          <p className="text-sm text-muted-foreground">
            AgentShield command-line interface — run security commands directly
          </p>
        </div>
        <div className="flex gap-2 flex-wrap">
          {PRESETS.map((p) => (
            <Button
              key={p.command + p.args}
              size="sm"
              variant="outline"
              onClick={() => runCommand(p.command, p.args)}
              disabled={running}
              className="text-xs"
            >
              {p.label}
            </Button>
          ))}
        </div>
      </div>

      <Card className="bg-[#0a0a0a] border-zinc-800 overflow-hidden">
        {/* Title bar */}
        <div className="flex items-center gap-2 px-4 py-2 bg-zinc-900 border-b border-zinc-800">
          <div className="flex gap-1.5">
            <div className="w-3 h-3 rounded-full bg-red-500" />
            <div className="w-3 h-3 rounded-full bg-yellow-500" />
            <div className="w-3 h-3 rounded-full bg-green-500" />
          </div>
          <span className="text-xs text-zinc-500 font-mono ml-2">agentshield — bash</span>
          <Badge variant="outline" className="ml-auto text-xs text-zinc-500">
            ~/agentshield
          </Badge>
        </div>

        {/* Terminal body */}
        <div className="p-4 font-mono text-sm min-h-[500px] max-h-[700px] overflow-y-auto">
          {/* Welcome message */}
          {history.length === 0 && (
            <div className="text-zinc-500">
              <p>AgentShield CLI v0.1.0</p>
              <p>Type a command or click a preset above.</p>
              <p className="mt-2">Available commands:</p>
              <p className="text-[#00ff41]">  scan &lt;path&gt;      Scan a skill directory</p>
              <p className="text-[#00ff41]">  posture           Run posture audit</p>
              <p className="text-[#00ff41]">  shield &quot;text&quot;     Check for leaked secrets</p>
              <p className="mt-2" />
            </div>
          )}

          {/* Command history */}
          {history.map((entry, i) => (
            <div key={i} className="mb-4">
              {/* Prompt + command */}
              <div className="flex">
                <span className="text-[#00ff41] select-none">agentshield</span>
                <span className="text-cyan-400 select-none">:</span>
                <span className="text-blue-400 select-none">~</span>
                <span className="text-zinc-400 select-none">$ </span>
                <span className="text-white">{entry.command}</span>
              </div>

              {/* Output lines */}
              {entry.typing ? (
                <div className="text-zinc-500 mt-1 animate-pulse">Running...</div>
              ) : (
                <div className="mt-1 whitespace-pre-wrap">
                  {entry.lines.map((line, j) => (
                    <div key={j} className={STYLE_MAP[line.style] || STYLE_MAP.normal}>
                      {line.text}
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}

          <div ref={bottomRef} />

          {/* Cursor line */}
          {!running && (
            <div className="flex">
              <span className="text-[#00ff41] select-none">agentshield</span>
              <span className="text-cyan-400 select-none">:</span>
              <span className="text-blue-400 select-none">~</span>
              <span className="text-zinc-400 select-none">$ </span>
              <span className="inline-block w-2 h-4 bg-zinc-400 animate-pulse" />
            </div>
          )}
        </div>
      </Card>
    </div>
  );
}
