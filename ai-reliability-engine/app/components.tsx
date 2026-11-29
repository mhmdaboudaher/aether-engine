"use client";
import React, { useState } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export function LegalAndComplianceFooter() {
  return (
    <footer className="border-t border-slate-800/80 bg-slate-950/90 py-6 px-6 text-xs text-slate-400">
      <div className="max-w-6xl mx-auto flex flex-col sm:flex-row justify-between items-center gap-4">
        <div className="font-mono text-[11px]">
          <span className="text-white font-bold">AETHER APEX v4.0</span> • Zero-Knowledge AI Reliability Engine • Public Beta
        </div>
        <div className="flex flex-wrap gap-4 text-[11px] font-mono">
          <span>🔒 Client-Side Vault</span>
          <span>🛡️ Per-Tenant HMAC</span>
          <span>📊 Wilson & Bootstrap Telemetry</span>
        </div>
      </div>
    </footer>
  );
}

export function InteractiveCodeShowcase() {
  const [lang, setLang] = useState<"python" | "ts" | "curl">("python");
  const [copied, setCopied] = useState(false);

  const snippets = {
    python: `import httpx

res = httpx.post("${API_URL}/api/v1/gateway/completions", json={
    "prompt": "Summarize Q4 financial report",
    "tenant_id": "org_acme_01",
    "risk_tier": "high",
    "routing_mode": "smart_save"
})
print(res.json()["response"])`,
    ts: `const res = await fetch("${API_URL}/api/v1/gateway/completions", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    prompt: "Summarize Q4 financial report",
    tenant_id: "org_acme_01",
    risk_tier: "high",
    routing_mode: "smart_save"
  })
});
const data = await res.json();`,
    curl: `curl -X POST "${API_URL}/api/v1/gateway/completions" \\
  -H "Content-Type: application/json" \\
  -d '{"prompt":"Summarize Q4 report","tenant_id":"org_acme_01","routing_mode":"smart_save"}'`
  };

  const copyCode = () => {
    navigator.clipboard.writeText(snippets[lang]);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="glass-panel rounded-2xl p-5 mb-6 border-slate-800">
      <div className="flex flex-wrap justify-between items-center gap-3 mb-3">
        <div className="text-xs font-bold text-white">⚡ 1-Line Drop-In Integration</div>
        <div className="flex items-center gap-1.5 text-xs">
          {(["python", "ts", "curl"] as const).map((l) => (
            <button key={l} onClick={() => setLang(l)} className={`px-2.5 py-1 rounded-lg font-mono uppercase cursor-pointer ${lang === l ? "bg-sky-500 text-slate-950 font-bold" : "bg-slate-900 text-slate-400"}`}>{l}</button>
          ))}
          <button onClick={copyCode} className="px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-sky-300 font-mono cursor-pointer ml-2">
            {copied ? "✓ Copied" : "Copy"}
          </button>
        </div>
      </div>
      <pre className="bg-slate-950 border border-slate-800/90 rounded-xl p-4 text-xs font-mono text-sky-300 overflow-x-auto">{snippets[lang]}</pre>
    </div>
  );
}
export function NeuralTopology({ activeMode, tracesCount }: { activeMode: string | null; tracesCount: number }) {
  const steps = [
    { title: "1. Browser Vault", desc: "Client-Side PII Tokenization", active: true },
    { title: "2. Edge Guardrail", desc: "Rate Limit & Injection Filter", active: true },
    { title: "3. Tenant Cache", desc: "Isolated 15m TTL Lookup", active: true },
    { title: "4. Circuit Router", desc: "Smart FinOps + Auto-Failover", active: !!activeMode || tracesCount > 0 },
  ];

  return (
    <div className="glass-panel rounded-2xl p-5 mb-6">
      <div className="text-[10px] font-mono uppercase text-sky-400 mb-3">Live Zero-Knowledge Execution Pipeline</div>
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
        {steps.map((s, i) => (
          <div key={i} className={`p-3.5 rounded-xl border ${s.active ? "bg-slate-950/90 border-sky-500/40" : "bg-slate-950/40 border-slate-800"}`}>
            <div className="text-xs font-bold text-white flex items-center justify-between">
              <span>{s.title}</span>
              <span className={`w-2 h-2 rounded-full ${activeMode ? "bg-amber-400 animate-ping" : "bg-emerald-400"}`} />
            </div>
            <div className="text-[11px] text-slate-400 mt-1">{s.desc}</div>
          </div>
        ))}
      </div>
    </div>
  );
}

export function TelemetryAndTerminal({ traces }: { traces: any[] }) {
  const recent = traces.slice(0, 8);
  return (
    <div className="glass-panel rounded-2xl p-5 space-y-3">
      <div className="flex justify-between items-center">
        <span className="text-xs font-bold text-white">🖥️ Live Redacted Telemetry Stream</span>
        <span className="text-[10px] font-mono text-emerald-400">● REALTIME CONNECTED</span>
      </div>
      <div className="bg-slate-950 border border-slate-800 rounded-xl p-4 font-mono text-[11px] space-y-1.5 max-h-56 overflow-y-auto">
        {recent.length === 0 ? (
          <div className="text-slate-500">Waiting for incoming tenant requests...</div>
        ) : (
          recent.map((t) => (
            <div key={t.id} className="flex flex-wrap justify-between gap-2 border-b border-slate-900 pb-1">
              <span className="text-slate-300 truncate max-w-md">[{t.agent_name}] {t.prompt}</span>
              <span className="text-sky-400">{t.status.toUpperCase()} • {t.latency}ms</span>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
export function GuardrailRulesPanel() {
  const rules = [
    { name: "Client-Side Reversible Vault", status: "ACTIVE", desc: "Tokenizes Credit Cards, Emails, and Phones inside browser memory before network transmission." },
    { name: "Per-Tenant HMAC-SHA256 Redaction", status: "ACTIVE", desc: "Applies tenant-specific secret peppers for server-side audit logs without storing raw PII." },
    { name: "Tenant-Isolated Cache (15m TTL)", status: "ACTIVE", desc: "Scopes cache keys strictly to tenant_id to prevent cross-tenant data leakage." },
    { name: "Circuit Breaker & Token Rate Limit", status: "ACTIVE", desc: "Trips upstream failover for 60s after 3 consecutive failures and caps tenants at 30 req/min." },
  ];

  return (
    <section className="glass-panel rounded-2xl p-6 space-y-4">
      <h2 className="text-base font-bold text-white">Defense-in-Depth Security & Privacy Architecture</h2>
      <div className="grid md:grid-cols-2 gap-4">
        {rules.map((r, i) => (
          <div key={i} className="bg-slate-950/90 border border-slate-800 rounded-xl p-4 space-y-1.5">
            <div className="flex justify-between items-center">
              <span className="font-bold text-xs text-white">{r.name}</span>
              <span className="px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-400 font-mono text-[10px] font-bold">{r.status}</span>
            </div>
            <p className="text-xs text-slate-400 leading-relaxed">{r.desc}</p>
          </div>
        ))}
      </div>
    </section>
  );
}
export function PricingAndFinOps({ onLeadSaved }: { onLeadSaved?: () => void }) {
  const [monthlyReqs, setMonthlyReqs] = useState(25000);
  const [email, setEmail] = useState("");
  const [plan, setPlan] = useState("Pro Startup ($49/mo - 2028)");
  const [promo, setPromo] = useState("");
  const [status, setStatus] = useState("");

  const standardBill = Math.round(monthlyReqs * 0.002);
  const aetherBill = Math.round(standardBill * 0.78);
  const grossAnnualSavings = (standardBill - aetherBill) * 12;

  const handleJoin = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email.trim()) return;
    setStatus("Submitting...");
    try {
      const res = await fetch(`${API_URL}/api/v1/waitlist`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, plan, promo_code: promo }),
      });
      if (res.ok) {
        setStatus("✅ Registered! Your early-access rate is locked for commercial launch.");
        setEmail("");
        if (onLeadSaved) onLeadSaved();
      } else {
        setStatus("⚠️ Error saving registration.");
      }
    } catch {
      setStatus("⚠️ Network error connecting to gateway.");
    }
  };

  return (
    <section className="space-y-8">
      <div className="glass-panel rounded-2xl p-6 space-y-5 border-sky-500/30">
        <div className="flex flex-wrap justify-between items-center gap-4">
          <div>
            <span className="px-2.5 py-1 rounded-full bg-sky-500/15 text-sky-400 text-[10px] font-mono font-bold">
              REALISTIC FINOPS ESTIMATOR (2026 RATES)
            </span>
            <h2 className="text-lg font-bold text-white mt-2">Conservative Cost Reduction Simulator</h2>
            <p className="text-xs text-slate-400">
              Based on $0.002/req average LLM cost and up to 22% estimated reduction from tenant-isolated caching & routing (actual savings vary by workload).
            </p>
          </div>
          <div className="text-right">
            <div className="text-[10px] font-mono uppercase text-slate-400">Est. Gross Annual Reduction</div>
            <div className="text-2xl sm:text-3xl font-black text-emerald-400">up to ${grossAnnualSavings.toLocaleString()}/yr</div>
          </div>
        </div>

        <input
          type="range"
          min={5000}
          max={250000}
          step={5000}
          value={monthlyReqs}
          onChange={(e) => setMonthlyReqs(Number(e.target.value))}
          className="w-full accent-sky-400 cursor-pointer"
        />

        <div className="grid grid-cols-3 gap-4 bg-slate-950/80 border border-slate-800 rounded-xl p-4 font-mono text-xs">
          <div>
            <div className="text-slate-400 text-[10px]">Monthly Volume</div>
            <div className="text-white font-bold mt-1">{monthlyReqs.toLocaleString()} req/mo</div>
          </div>
          <div>
            <div className="text-slate-400 text-[10px]">Direct LLM Bill</div>
            <div className="text-rose-400 font-bold mt-1">${standardBill.toLocaleString()}/mo</div>
          </div>
          <div>
            <div className="text-slate-400 text-[10px]">With AETHER (up to 22% off)</div>
            <div className="text-emerald-400 font-bold mt-1">${aetherBill.toLocaleString()}/mo</div>
          </div>
        </div>
      </div>
      <div className="grid md:grid-cols-3 gap-5">
        <div className="glass-panel rounded-2xl p-6 space-y-4">
          <div className="text-xs font-mono text-sky-400 font-bold">DEVELOPER BETA (2026–2027)</div>
          <div className="text-2xl font-black text-white">$0 <span className="text-xs font-normal text-slate-400">/ month</span></div>
          <p className="text-xs text-slate-400">Free sandbox tier for individual builders testing edge redaction and tenant isolation.</p>
          <ul className="text-xs text-slate-300 space-y-2 border-t border-slate-800 pt-3">
            <li>✓ Up to 10,000 requests / month</li>
            <li>✓ Client-side PII tokenization vault</li>
            <li>✓ 7-day redacted audit log retention</li>
          </ul>
        </div>

        <div className="glass-panel rounded-2xl p-6 space-y-4 border-sky-500/50 relative">
          <span className="absolute -top-2.5 right-4 px-2.5 py-0.5 rounded-full bg-sky-500 text-slate-950 text-[10px] font-black">MOST POPULAR</span>
          <div className="text-xs font-mono text-emerald-400 font-bold">PRO STARTUP (PLANNED 2028)</div>
          <div className="text-2xl font-black text-white">$49 <span className="text-xs font-normal text-slate-400">/ month</span></div>
          <p className="text-xs text-slate-400">For early-stage startups running production AI agents with dedicated quotas.</p>
          <ul className="text-xs text-slate-300 space-y-2 border-t border-slate-800 pt-3">
            <li>✓ Up to 150,000 requests / month</li>
            <li>✓ Per-tenant HMAC redaction & caching</li>
            <li>✓ 30-day log retention & CSV/JSON export</li>
          </ul>
        </div>

        <div className="glass-panel rounded-2xl p-6 space-y-4">
          <div className="text-xs font-mono text-indigo-400 font-bold">SCALE & ENTERPRISE (2028)</div>
          <div className="text-2xl font-black text-white">$199+ <span className="text-xs font-normal text-slate-400">/ mo or Custom</span></div>
          <p className="text-xs text-slate-400">Dedicated infrastructure scaling for growing teams and custom enterprise SLAs.</p>
          <ul className="text-xs text-slate-300 space-y-2 border-t border-slate-800 pt-3">
            <li>✓ 1,000,000+ requests / month</li>
            <li>✓ Custom risk-tier deployment gates</li>
            <li>✓ Dedicated instances & priority support</li>
          </ul>
        </div>
      </div>

      <form onSubmit={handleJoin} className="glass-panel rounded-2xl p-6 space-y-4">
        <h3 className="text-sm font-bold text-white">Reserve Early Access & Lock Founding Member Rate</h3>
        <div className="grid sm:grid-cols-3 gap-3 text-xs">
          <input
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="Work or developer email..."
            className="px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-white"
          />
          <select
            value={plan}
            onChange={(e) => setPlan(e.target.value)}
            className="px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-white"
          >
            <option>Developer Beta ($0/mo)</option>
            <option>Pro Startup ($49/mo - 2028)</option>
            <option>Scale & Enterprise ($199+/mo - 2028)</option>
          </select>
          <input
            type="text"
            value={promo}
            onChange={(e) => setPromo(e.target.value)}
            placeholder="Optional referral code..."
            className="px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-white"
          />
        </div>
        <button type="submit" className="btn-glow px-5 py-2.5 rounded-xl bg-gradient-to-r from-sky-400 to-indigo-500 text-slate-950 text-xs font-black cursor-pointer">
          Join Early Access List →
        </button>
        {status && <div className="text-xs font-mono text-emerald-400">{status}</div>}
      </form>
    </section>
  );
}


export function SDKAndKeysTab() {
  const [label, setLabel] = useState("Production Agent Key");
  const [apiKey, setApiKey] = useState("");
  const [loading, setLoading] = useState(false);

  const createKey = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/api/v1/keys/generate?label=${encodeURIComponent(label)}`, { method: "POST" });
      const data = await res.json();
      if (data.api_key) setApiKey(data.api_key);
    } catch (e) { console.error(e); }
    finally { setLoading(false); }
  };

  return (
    <section className="glass-panel rounded-2xl p-6 space-y-4">
      <h2 className="text-base font-bold text-white">Tenant-Isolated API Keys</h2>
      <p className="text-xs text-slate-400">Generate scoped gateway keys for your applications and agents.</p>
      <div className="flex flex-col sm:flex-row gap-3">
        <input type="text" value={label} onChange={(e) => setLabel(e.target.value)} className="flex-1 px-4 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-xs text-white" />
        <button onClick={createKey} disabled={loading} className="btn-glow px-5 py-2.5 rounded-xl bg-gradient-to-r from-sky-400 to-indigo-500 text-slate-950 text-xs font-black cursor-pointer">
          {loading ? "Generating..." : "🔑 Issue Tenant Key"}
        </button>
      </div>
      {apiKey && (
        <div className="p-4 rounded-xl bg-slate-950 border border-emerald-500/40 font-mono text-xs text-emerald-400">
          Secret Key: <b>{apiKey}</b>
        </div>
      )}
    </section>
  );
}

export function RoadmapSection() {
  const phases = [
    { year: "2026 Q4", title: "v4.0 Public Beta Launch", desc: "Client-side reversible vault, tenant-isolated caching, Wilson score deployment gates, and bootstrap P99 telemetry." },
    { year: "2027", title: "Developer Community & Scale", desc: "Onboarding early-access developers, expanding multi-provider circuit breakers, and hardening infrastructure." },
    { year: "2028", title: "Enterprise Evaluation & Commercial Launch", desc: "Launching calibrated AI evaluation suites, multi-step agent tracing, and commercial SaaS tiers." },
  ];

  return (
    <section className="glass-panel rounded-2xl p-6 space-y-4">
      <h2 className="text-base font-bold text-white">Product & Engineering Roadmap (2026–2028)</h2>
      <div className="grid md:grid-cols-3 gap-4">
        {phases.map((p, i) => (
          <div key={i} className="bg-slate-950/90 border border-slate-800 rounded-xl p-4 space-y-2">
            <span className="px-2.5 py-1 rounded-full bg-sky-500/15 text-sky-400 font-mono text-[10px] font-bold">{p.year}</span>
            <div className="font-bold text-sm text-white">{p.title}</div>
            <p className="text-xs text-slate-400 leading-relaxed">{p.desc}</p>
          </div>
        ))}
      </div>
    </section>
  );
}

export function InspectorModal({ trace, nodes, onClose }: { trace: any; nodes: any[]; onClose: () => void }) {
  if (!trace) return null;
  return (
    <div className="fixed inset-0 bg-black/85 backdrop-blur-md flex items-center justify-center z-50 p-4" onClick={onClose}>
      <div className="glass-panel border-sky-500/40 rounded-2xl max-w-lg w-full p-6 space-y-4 font-mono text-xs" onClick={(e) => e.stopPropagation()}>
        <div className="flex justify-between items-center border-b border-slate-800 pb-3">
          <span className="font-bold text-white">Trace Audit Inspector #{trace.id}</span>
          <button onClick={onClose} className="text-slate-400 hover:text-white cursor-pointer">✕</button>
        </div>
        <div className="space-y-2 text-slate-300">
          <div><span className="text-slate-500">Agent:</span> {trace.agent_name}</div>
          <div><span className="text-slate-500">Status:</span> <b className="text-emerald-400">{trace.status}</b> ({trace.latency}ms)</div>
          <div><span className="text-slate-500">Security Note:</span> {trace.error_message || "Verified"}</div>
          <div className="bg-slate-950 p-3 rounded-xl border border-slate-800"><span className="text-slate-500 block mb-1">Redacted Prompt:</span>{trace.prompt}</div>
          <div className="bg-slate-950 p-3 rounded-xl border border-slate-800 max-h-40 overflow-y-auto"><span className="text-slate-500 block mb-1">Response Summary:</span>{trace.response}</div>
        </div>
      </div>
    </div>
  );
}
