"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Separator } from "@/components/ui/separator";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001";

type Credential = {
  name: string;
  service: string;
  allowed_scopes: string[];
  created_at: string;
  last_used: string | null;
};

type AuditEntry = {
  id: number;
  event_type: string;
  details: Record<string, unknown>;
  created_at: string;
};

export default function VaultPage() {
  const [credentials, setCredentials] = useState<Credential[]>([]);
  const [auditLog, setAuditLog] = useState<AuditEntry[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [formName, setFormName] = useState("");
  const [formService, setFormService] = useState("openai");
  const [formKey, setFormKey] = useState("");
  const [formScopes, setFormScopes] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function refresh() {
    try {
      const [credsRes, logsRes] = await Promise.all([
        fetch(`${API}/api/vault/list`),
        fetch(`${API}/api/vault/audit-log?limit=20`),
      ]);
      if (credsRes.ok) setCredentials(await credsRes.json());
      if (logsRes.ok) setAuditLog(await logsRes.json());
    } catch {
      setError("Cannot connect to backend");
    }
  }

  useEffect(() => { refresh(); }, []);

  async function handleStore() {
    if (!formName || !formKey) return;
    setLoading(true);
    setError("");
    try {
      const res = await fetch(`${API}/api/vault/store`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: formName,
          service: formService,
          api_key: formKey,
          allowed_scopes: formScopes ? formScopes.split(",").map((s) => s.trim()) : [],
        }),
      });
      if (!res.ok) {
        const data = await res.json();
        setError(data.detail || "Failed to store");
      } else {
        setFormName("");
        setFormKey("");
        setFormScopes("");
        setShowForm(false);
        await refresh();
      }
    } catch (e) {
      setError("Store failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleDelete(name: string) {
    try {
      await fetch(`${API}/api/vault/${name}`, { method: "DELETE" });
      await refresh();
    } catch {
      setError("Delete failed");
    }
  }

  const services = ["openai", "anthropic", "stripe", "github", "google", "aws", "slack", "supabase", "custom"];

  return (
    <div className="space-y-6">
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-2xl font-bold">Credential Vault</h1>
          <p className="text-muted-foreground text-sm">
            Store API keys securely. Agents use APIs through the proxy without ever seeing raw credentials.
          </p>
        </div>
        <Button
          onClick={() => setShowForm(!showForm)}
          className="bg-[#00ff41] text-black hover:bg-[#00cc33] font-medium"
        >
          {showForm ? "Cancel" : "Add Credential"}
        </Button>
      </div>

      {error && (
        <Card className="border-red-500/30">
          <CardContent className="pt-6">
            <p className="text-red-400 text-sm">{error}</p>
          </CardContent>
        </Card>
      )}

      {/* Add credential form */}
      {showForm && (
        <Card>
          <CardHeader>
            <CardTitle className="text-sm">Store New Credential</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="text-sm font-medium mb-1.5 block">Name</label>
                <input
                  className="w-full bg-muted border border-border rounded-md px-3 py-2 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-[#00ff41]/30"
                  value={formName}
                  onChange={(e) => setFormName(e.target.value)}
                  placeholder="my-openai-key"
                />
              </div>
              <div>
                <label className="text-sm font-medium mb-1.5 block">Service</label>
                <select
                  className="w-full bg-muted border border-border rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-[#00ff41]/30"
                  value={formService}
                  onChange={(e) => setFormService(e.target.value)}
                >
                  {services.map((s) => (
                    <option key={s} value={s}>{s}</option>
                  ))}
                </select>
              </div>
            </div>
            <div>
              <label className="text-sm font-medium mb-1.5 block">API Key</label>
              <input
                type="password"
                className="w-full bg-muted border border-border rounded-md px-3 py-2 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-[#00ff41]/30"
                value={formKey}
                onChange={(e) => setFormKey(e.target.value)}
                placeholder="sk-..."
              />
            </div>
            <div>
              <label className="text-sm font-medium mb-1.5 block">Allowed Domains (comma-separated, optional)</label>
              <input
                className="w-full bg-muted border border-border rounded-md px-3 py-2 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-[#00ff41]/30"
                value={formScopes}
                onChange={(e) => setFormScopes(e.target.value)}
                placeholder="api.openai.com, api.stripe.com"
              />
              <p className="text-xs text-muted-foreground mt-1">Leave empty to use default domains for the service</p>
            </div>
            <Button
              onClick={handleStore}
              disabled={loading || !formName || !formKey}
              className="bg-[#00ff41] text-black hover:bg-[#00cc33]"
            >
              {loading ? "Encrypting..." : "Store Credential"}
            </Button>
          </CardContent>
        </Card>
      )}

      {/* Stored credentials */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg flex items-center gap-2">
            Stored Credentials
            <Badge variant="outline">{credentials.length}</Badge>
          </CardTitle>
        </CardHeader>
        <CardContent>
          {credentials.length === 0 ? (
            <p className="text-muted-foreground text-sm py-8 text-center">
              No credentials stored yet. Click &ldquo;Add Credential&rdquo; to store an API key securely.
            </p>
          ) : (
            <div className="space-y-2">
              {credentials.map((c) => (
                <div
                  key={c.name}
                  className="flex items-center justify-between p-3 rounded-lg bg-muted/50 border border-border/50"
                >
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-lg bg-[#00ff41]/5 border border-[#00ff41]/20 flex items-center justify-center">
                      <span className="text-[#00ff41] text-lg">{"\u{1F511}"}</span>
                    </div>
                    <div>
                      <div className="font-medium text-sm font-mono">{c.name}</div>
                      <div className="text-xs text-muted-foreground">
                        {c.service}
                        {c.allowed_scopes.length > 0 && (
                          <> &middot; {c.allowed_scopes.join(", ")}</>
                        )}
                      </div>
                      <div className="text-xs text-muted-foreground">
                        Added {new Date(c.created_at).toLocaleDateString()}
                        {c.last_used && <> &middot; Last used {new Date(c.last_used).toLocaleString()}</>}
                      </div>
                    </div>
                  </div>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => handleDelete(c.name)}
                    className="text-red-400 hover:text-red-300 hover:bg-red-500/10"
                  >
                    Delete
                  </Button>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* How it works */}
      <Card>
        <CardHeader>
          <CardTitle className="text-sm text-muted-foreground">How the Credential Proxy Works</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-center gap-2 text-sm font-mono py-4 overflow-x-auto">
            <div className="px-3 py-2 rounded border border-border bg-muted text-center shrink-0">
              <div className="text-xs text-muted-foreground">AI Agent</div>
              <div className="font-bold">Never sees key</div>
            </div>
            <span className="text-[#00ff41] shrink-0">{"\u2192"}</span>
            <div className="px-3 py-2 rounded border border-[#00ff41]/30 bg-[#00ff41]/5 text-center shrink-0">
              <div className="text-xs text-[#00ff41]">AgentShield Proxy</div>
              <div className="font-bold">Injects credential</div>
            </div>
            <span className="text-[#00ff41] shrink-0">{"\u2192"}</span>
            <div className="px-3 py-2 rounded border border-border bg-muted text-center shrink-0">
              <div className="text-xs text-muted-foreground">External API</div>
              <div className="font-bold">Receives auth</div>
            </div>
          </div>
          <p className="text-xs text-muted-foreground text-center mt-2">
            Even if the agent is compromised via prompt injection, it cannot exfiltrate credentials it never had.
          </p>
        </CardContent>
      </Card>

      {/* Audit log */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg flex items-center gap-2">
            Audit Log
            <Badge variant="outline">{auditLog.length}</Badge>
          </CardTitle>
        </CardHeader>
        <CardContent>
          {auditLog.length === 0 ? (
            <p className="text-muted-foreground text-sm py-4 text-center">No vault activity yet.</p>
          ) : (
            <ScrollArea className="max-h-[300px]">
              <div className="space-y-1.5">
                {auditLog.map((entry) => (
                  <div key={entry.id} className="flex items-center gap-3 p-2 rounded text-sm bg-muted/30">
                    <Badge
                      variant="outline"
                      className={
                        entry.event_type === "vault_store"
                          ? "bg-[#00ff41]/10 text-[#00ff41] border-[#00ff41]/30"
                          : entry.event_type === "vault_delete"
                            ? "bg-red-500/10 text-red-400 border-red-500/30"
                            : "bg-blue-500/10 text-blue-400 border-blue-500/30"
                      }
                    >
                      {entry.event_type.replace("vault_", "")}
                    </Badge>
                    <span className="text-xs font-mono text-muted-foreground flex-1">
                      {JSON.stringify(entry.details)}
                    </span>
                    <span className="text-xs text-muted-foreground shrink-0">
                      {new Date(entry.created_at).toLocaleString()}
                    </span>
                  </div>
                ))}
              </div>
            </ScrollArea>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
