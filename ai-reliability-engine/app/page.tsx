"use client";
import React, { useState, useEffect } from "react";
import { LegalAndComplianceFooter, InteractiveCodeShowcase, NeuralTopology, TelemetryAndTerminal, GuardrailRulesPanel, PricingAndFinOps, SDKAndKeysTab, RoadmapSection, InspectorModal } from "./components";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function EnterpriseDashboard() {
  const [traces, setTraces] = useState<any[]>([]);
  const [nodes, setNodes] = useState<any[]>([]);
  const [activeSection, setActiveSection] = useState("overview");
  const [openGroups, setOpenGroups] = useState<Record<string, boolean>>({ ops: true, sec: true, biz: true });
  const [filter, setFilter] = useState("all");
  const [search, setSearch] = useState("");
  const [customPrompt, setCustomPrompt] = useState("");
  const [providerKey, setProviderKey] = useState("");
  const [routingMode, setRoutingMode] = useState<"smart_save" | "max_power">("smart_save");
  const [liveReply, setLiveReply] = useState<any>(null);
  const [selected, setSelected] = useState<any>(null);
  const [sending, setSending] = useState<string | null>(null);

  const toggleGroup = (g: string) => setOpenGroups({ ...openGroups, [g]: !openGroups[g] });

  const fetchLive = async () => {
    try {
      const res = await fetch(`${API_URL}/api/v1/traces`);
      const data = await res.json();
      if (data.traces) setTraces(data.traces);
      if (data.nodes) setNodes(data.nodes);
    } catch (e) { console.error(e); }
  };

  useEffect(() => {
    fetchLive();
    const id = setInterval(fetchLive, 5000);
    return () => clearInterval(id);
  }, []);

  const runApexGateway = async (forceFail: boolean = false) => {
    if (!customPrompt.trim()) return;
    setSending(forceFail ? "heal" : "custom");
    setLiveReply(null);
    try {
      const res = await fetch(`${API_URL}/api/v1/gateway/completions`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          prompt: customPrompt,
          agent_name: "APEX_Gateway_Client",
          routing_mode: routingMode,
          user_api_key: providerKey,
          force_primary_fail: forceFail,
        }),
      });
      const data = await res.json();
      if (!res.ok) {
        setLiveReply({ error: data.detail || "Gateway execution error" });
      } else {
        setLiveReply(data);
        await fetchLive();
      }
    } catch {
      setLiveReply({ error: "Network error reaching AETHER Gateway" });
    } finally {
      setSending(null);
    }
  };
  const exportFile = (format: "json" | "csv") => {
    const content = format === "json"
      ? JSON.stringify(traces, null, 2)
      : ["id,agent_name,status,latency,cost,prompt", ...traces.map((t) => `${t.id},${t.agent_name},${t.status},${t.latency},${t.cost},"${t.prompt.replace(/"/g, '""')}"`)].join("\n");
    const blob = new Blob([content], { type: format === "json" ? "application/json" : "text/csv" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `aether_apex_logs.${format}`;
    a.click();
  };

  const filtered = traces.filter((t) => (filter === "all" || t.status === filter) && (t.agent_name.toLowerCase().includes(search.toLowerCase()) || t.prompt.toLowerCase().includes(search.toLowerCase())));
  const healedCount = traces.filter((t) => t.status === "healed").length;
  const cacheCount = traces.filter((t) => t.status === "cache_hit").length;
  const blockedCount = traces.filter((t) => t.status === "blocked_attack").length;
  const leadsCount = traces.filter((t) => t.agent_name.startsWith("NEW_LEAD")).length;

  const navGroups = [
    { key: "ops", title: "OPERATIONS & MESH", items: [{ id: "overview", icon: "⚡", label: "Command Center" }, { id: "logs", icon: "📊", label: "Execution Logs" }] },
    { key: "sec", title: "SECURITY & DEVELOPERS", items: [{ id: "firewall", icon: "🛡️", label: "Live AI Gateway" }, { id: "rules", icon: "⚙️", label: "Guardrail Rules" }, { id: "sdk", icon: "🔑", label: "API Keys & SDK" }] },
    { key: "biz", title: "BUSINESS & VISION", items: [{ id: "pricing", icon: "💎", label: "Pricing & ROI" }, { id: "roadmap", icon: "🗺️", label: "2026–2028 Roadmap" }] },
  ];

  return (
    <div className="min-h-screen cyber-grid font-sans flex flex-col justify-between">
      <div className="flex flex-col lg:flex-row flex-1">
        <aside className="w-full lg:w-64 bg-slate-950/95 border-b lg:border-b-0 lg:border-r border-slate-800/90 p-5 flex flex-col justify-between shrink-0">
          <div>
            <div className="flex items-center gap-3 mb-7 px-1">
              <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-sky-400 to-indigo-600 flex items-center justify-center font-black text-slate-950">⚡</div>
              <div>
                <div className="font-bold text-sm text-white">AETHER APEX</div>
                <div className="text-[10px] font-mono text-emerald-400">● AUTONOMOUS v3.0</div>
              </div>
            </div>
            <div className="space-y-4">
              {navGroups.map((group) => (
                <div key={group.key}>
                  <button onClick={() => toggleGroup(group.key)} className="w-full flex justify-between items-center px-2 py-1 text-[10px] font-mono font-bold tracking-wider text-slate-500 hover:text-slate-300 cursor-pointer">
                    <span>{group.title}</span><span>{openGroups[group.key] ? "▾" : "▸"}</span>
                  </button>
                  {openGroups[group.key] && (
                    <div className="mt-1.5 space-y-1">
                      {group.items.map((item) => (
                        <button key={item.id} onClick={() => setActiveSection(item.id)} className={`w-full text-left px-3 py-2.5 rounded-xl text-xs font-semibold flex items-center gap-2.5 cursor-pointer transition ${activeSection === item.id ? "bg-gradient-to-r from-sky-500/20 to-indigo-500/10 border border-sky-500/40 text-white" : "text-slate-400 hover:bg-slate-900 hover:text-slate-200"}`}>
                          <span>{item.icon}</span><span>{item.label}</span>
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
          <div className="hidden lg:block bg-slate-900/80 border border-slate-800 rounded-xl p-3.5 mt-6 text-[11px] font-mono space-y-1">
            <div className="text-emerald-400 font-bold">● CACHE & CLOUD LIVE</div>
            <div className="text-slate-400">Cache Hits: {cacheCount} • Leads: {leadsCount}</div>
          </div>
        </aside>

        <main className="flex-1 p-6 max-w-6xl mx-auto w-full relative">
          <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[550px] h-[180px] bg-sky-500/15 blur-[110px] pointer-events-none" />
          <div className="mb-8 pt-2 pb-4 border-b border-slate-800/80 relative z-10">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-500/10 border border-indigo-500/30 text-indigo-300 text-[10px] font-mono mb-3">
              <span>✦</span> SEMANTIC CACHE • SMART COST ROUTER • ZERO-TRUST FIREWALL
            </div>
            <h1 className="text-2xl sm:text-4xl font-black tracking-tight bg-gradient-to-r from-white via-slate-100 to-sky-400 bg-clip-text text-transparent leading-tight">
              Self-Healing Reliability & Zero-Trust Security for Production AI
            </h1>
            <p className="text-xs sm:text-sm text-slate-400 mt-2 max-w-2xl">
              Scrub sensitive PII in memory, serve repeated prompts in 2ms from Semantic Cache, and auto-failover across LLMs with zero downtime.
            </p>
          </div>
          {activeSection === "overview" && (
            <>
              <InteractiveCodeShowcase />
              <NeuralTopology activeMode={sending} tracesCount={traces.length} />
              <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
                <div className="glass-panel rounded-2xl p-4"><span className="text-[10px] uppercase text-slate-400">Real Traces</span><div className="text-2xl font-black mt-1">{traces.length}</div></div>
                <div className="glass-panel rounded-2xl p-4"><span className="text-[10px] uppercase text-slate-400">Auto-Healed</span><div className="text-2xl font-black mt-1 text-amber-400">{healedCount}</div></div>
                <div className="glass-panel rounded-2xl p-4"><span className="text-[10px] uppercase text-slate-400">Cache Hits (2ms)</span><div className="text-2xl font-black mt-1 text-sky-400">{cacheCount}</div></div>
                <div className="glass-panel rounded-2xl p-4"><span className="text-[10px] uppercase text-slate-400">Attacks Blocked</span><div className="text-2xl font-black mt-1 text-rose-400">{blockedCount}</div></div>
              </div>
              <TelemetryAndTerminal traces={traces} />
            </>
          )}

          {activeSection === "firewall" && (
            <div className="space-y-6">
              <div className="glass-panel rounded-2xl p-6 space-y-4">
                <div className="flex flex-wrap justify-between items-center gap-3">
                  <div>
                    <h2 className="text-base font-bold text-white">APEX Real Multi-LLM Gateway & Semantic Cache</h2>
                    <p className="text-xs text-slate-400">Send the same prompt twice to see Semantic Cache hit in ~2ms at $0.00 cost!</p>
                  </div>
                  <div className="flex bg-slate-950 p-1 rounded-xl border border-slate-800 text-xs">
                    <button onClick={() => setRoutingMode("smart_save")} className={`px-3 py-1.5 rounded-lg font-bold cursor-pointer ${routingMode === "smart_save" ? "bg-emerald-500/20 text-emerald-400" : "text-slate-400"}`}>💰 Smart FinOps Router</button>
                    <button onClick={() => setRoutingMode("max_power")} className={`px-3 py-1.5 rounded-lg font-bold cursor-pointer ${routingMode === "max_power" ? "bg-sky-500/20 text-sky-400" : "text-slate-400"}`}>🚀 Max Power 70B</button>
                  </div>
                </div>
                <input type="password" value={providerKey} onChange={(e) => setProviderKey(e.target.value)} placeholder="Optional: Paste your Groq (gsk_...) or OpenAI (sk-...) API Key..." className="w-full px-4 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-xs text-sky-300 font-mono" />
                <div className="flex flex-col sm:flex-row gap-2.5">
                  <input type="text" value={customPrompt} onChange={(e) => setCustomPrompt(e.target.value)} placeholder="Ask anything, or test PII (e.g. Visa 4532 0151 1283 0366)..." className="flex-1 px-4 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-xs text-white font-mono" />
                  <button onClick={() => runApexGateway(false)} disabled={!!sending} className="btn-glow px-5 py-2.5 rounded-xl bg-gradient-to-r from-sky-400 to-indigo-500 text-slate-950 text-xs font-black cursor-pointer">{sending === "custom" ? "Routing..." : "Execute Real Call ➔"}</button>
                  <button onClick={() => runApexGateway(true)} disabled={!!sending} className="btn-glow px-4 py-2.5 rounded-xl bg-amber-500/20 border border-amber-500/50 text-amber-300 text-xs font-bold cursor-pointer">⚡ Test Failover</button>
                </div>
                {liveReply && (
                  <div className={`p-4 rounded-xl border font-mono text-xs space-y-2 ${liveReply.error ? "bg-rose-950/40 border-rose-500/40 text-rose-300" : "bg-slate-950 border-emerald-500/40 text-slate-200"}`}>
                    {liveReply.error ? (
                      <div>⚠️ {liveReply.error}</div>
                    ) : (
                      <>
                        <div className="flex flex-wrap justify-between gap-2 text-[11px] text-emerald-400 border-b border-slate-800 pb-2">
                          <span>STATUS: <b>{liveReply.status.toUpperCase()}</b> • MODEL: <b>{liveReply.model_used}</b></span>
                          <span>SPEED: <b>{liveReply.latency_ms}ms</b> • SAVED vs GPT-4: <b className="text-amber-300">${liveReply.saved_usd}</b></span>
                        </div>
                        <div className="whitespace-pre-wrap leading-relaxed">{liveReply.response}</div>
                      </>
                    )}
                  </div>
                )}
              </div>
              <NeuralTopology activeMode={sending} tracesCount={traces.length} />
            </div>
          )}

          {activeSection === "rules" && <GuardrailRulesPanel />}

          {activeSection === "logs" && (
            <div className="glass-panel rounded-2xl p-6">
              <div className="flex flex-wrap justify-between items-center gap-4 mb-5">
                <h3 className="text-sm font-bold uppercase text-white">Real Supabase Execution Logs</h3>
                <div className="flex flex-wrap gap-2">
                  <input type="text" placeholder="Search..." value={search} onChange={(e) => setSearch(e.target.value)} className="px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-xs text-white" />
                  {["all", "cache_hit", "healed", "blocked_attack", "success"].map((st) => (
                    <button key={st} onClick={() => setFilter(st)} className={`btn-glow px-3 py-1.5 rounded-lg text-xs font-semibold capitalize cursor-pointer ${filter === st ? "bg-sky-500 text-slate-950 font-bold" : "bg-slate-900 text-slate-400"}`}>{st.replace("_", " ")}</button>
                  ))}
                  <button onClick={() => exportFile("csv")} className="btn-glow px-3 py-1.5 rounded-lg bg-emerald-500/15 border border-emerald-500/40 text-emerald-300 text-xs font-bold cursor-pointer">⬇ CSV</button>
                  <button onClick={() => exportFile("json")} className="btn-glow px-3 py-1.5 rounded-lg bg-sky-500/15 border border-sky-500/40 text-sky-300 text-xs font-bold cursor-pointer">⬇ JSON</button>
                </div>
              </div>
              <div className="space-y-2.5">
                {filtered.map((t) => (
                  <div key={t.id} onClick={() => setSelected(t)} className="bg-slate-950/80 hover:bg-slate-900 border border-slate-800 rounded-xl p-4 flex justify-between items-center gap-4 cursor-pointer transition">
                    <div className="max-w-xl"><div className="font-bold text-sm">{t.agent_name}</div><div className="text-xs text-slate-400 mt-1 truncate font-mono">{t.prompt}</div></div>
                    <div className="flex items-center gap-3 font-mono text-xs">
                      <span className={`px-2.5 py-1 rounded-full font-bold uppercase ${t.status === "cache_hit" ? "bg-sky-500/15 text-sky-400" : t.status === "healed" ? "bg-amber-500/15 text-amber-400" : t.status === "blocked_attack" ? "bg-rose-500/15 text-rose-400" : "bg-emerald-500/15 text-emerald-400"}`}>{t.status}</span>
                      <span>{t.latency}ms</span>
                      <span className="text-sky-400">Inspect →</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {activeSection === "pricing" && <PricingAndFinOps onLeadSaved={fetchLive} />}
          {activeSection === "sdk" && <SDKAndKeysTab />}
          {activeSection === "roadmap" && <RoadmapSection />}
        </main>
      </div>

      <LegalAndComplianceFooter />
      <InspectorModal trace={selected} nodes={selected ? nodes.filter((n) => n.trace_id === selected.id) : []} onClose={() => setSelected(null)} />
    </div>
  );
}
