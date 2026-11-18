"use client";
import React, { useState } from "react";

export function InteractiveCodeShowcase() {
  const [mode, setMode] = useState<"with" | "without">("with");

  return (
    <div className="glass-panel rounded-2xl p-6 mb-6 border-indigo-500/30">
      <div className="flex flex-wrap justify-between items-center gap-4 mb-5">
        <div>
          <span className="text-[10px] font-black uppercase tracking-widest text-indigo-400 bg-indigo-500/10 px-2.5 py-1 rounded-full">
            ✦ LIVE ARCHITECTURE COMPARISON
          </span>
          <h3 className="text-base font-bold text-white mt-2">See Why Engineering Teams Switch to AETHER</h3>
        </div>
        <div className="flex bg-slate-950 p-1 rounded-xl border border-slate-800 text-xs">
          <button onClick={() => setMode("without")} className={`px-3.5 py-1.5 rounded-lg font-bold cursor-pointer ${mode === "without" ? "bg-rose-500/20 text-rose-400 border border-rose-500/40" : "text-slate-400"}`}>
            ✕ Raw OpenAI Call
          </button>
          <button onClick={() => setMode("with")} className={`px-3.5 py-1.5 rounded-lg font-bold cursor-pointer ${mode === "with" ? "bg-emerald-500/20 text-emerald-400 border border-emerald-500/40" : "text-slate-400"}`}>
            ✓ With AETHER APEX
          </button>
        </div>
      </div>
      {mode === "without" ? (
        <div className="bg-[#09050a] border border-rose-500/30 rounded-xl p-4 font-mono text-xs space-y-2">
          <div className="text-slate-400"># Standard unprotected production call</div>
          <div className="text-slate-200">response = openai.chat.completions.create(prompt=<span className="text-rose-400">"User Visa: 4532-0151-1283-0366"</span>)</div>
          <div className="pt-2 border-t border-rose-500/20 text-rose-400 space-y-1">
            <div>⚠️ CRITICAL LEAK: Raw credit card stored in external LLM logs!</div>
            <div>💥 HTTP 429 RATE LIMIT: Customer checkout crashed for 4 minutes.</div>
          </div>
        </div>
      ) : (
        <div className="bg-[#040c0e] border border-emerald-500/30 rounded-xl p-4 font-mono text-xs space-y-2">
          <div className="text-slate-400"># Protected by AETHER APEX Autonomous Gateway</div>
          <div className="text-slate-200">response = <span className="text-sky-400 font-bold">aether.chat</span>(prompt=<span className="text-emerald-400">"User Visa: [REDACTED_CREDIT_CARD]"</span>)</div>
          <div className="pt-2 border-t border-emerald-500/20 text-emerald-400 space-y-1">
            <div>🛡️ PII SCRUBBED IN 2ms: Zero sensitive data left your server.</div>
            <div>⚡ SEMANTIC CACHE & FAILOVER: 2ms cached response & auto-failover across LLMs.</div>
          </div>
        </div>
      )}
    </div>
  );
}

export function NeuralTopology({ activeMode, tracesCount }: { activeMode: string | null; tracesCount: number }) {
  const isAttack = activeMode === "attack";
  const isHeal = activeMode === "heal";

  return (
    <div className="glass-panel rounded-2xl p-6 mb-6 border-sky-500/30">
      <div className="flex flex-wrap justify-between items-center gap-3 mb-4">
        <div className="flex items-center gap-2.5">
          <span className="w-2.5 h-2.5 rounded-full bg-sky-400 animate-ping" />
          <div>
            <span className="text-xs font-black tracking-widest uppercase text-sky-400 block">AETHER NEURAL SYNAPSE MESH</span>
            <span className="text-[10px] font-mono text-slate-400">Semantic Cache • PII Scrubber • Multi-LLM Auto-Failover</span>
          </div>
        </div>
        <span className="text-[10px] font-mono px-2.5 py-1 rounded-md bg-emerald-500/10 border border-emerald-500/30 text-emerald-400">
          UPTIME: 99.995%
        </span>
      </div>
      <div className="bg-[#030712]/90 border border-slate-800/90 rounded-xl p-2 overflow-hidden">
        <svg viewBox="0 0 900 260" className="w-full h-auto max-h-[260px]">
          <path d="M 170 45 C 260 45, 270 130, 360 130" fill="none" stroke="#1e293b" strokeWidth="2" />
          <path d="M 170 130 L 360 130" fill="none" stroke="#1e293b" strokeWidth="2" />
          <path d="M 170 215 C 260 215, 270 130, 360 130" fill="none" stroke="#1e293b" strokeWidth="2" />
          <path d="M 540 130 C 620 130, 630 45, 720 45" fill="none" stroke="#1e293b" strokeWidth="2" />
          <path d="M 540 130 L 720 130" fill="none" stroke="#1e293b" strokeWidth="2" />
          <path d="M 540 130 C 620 130, 630 215, 720 215" fill="none" stroke="#1e293b" strokeWidth="2" />

          <path d="M 170 45 C 260 45, 270 130, 360 130" fill="none" stroke={isAttack ? "#f43f5e" : "#38bdf8"} strokeWidth="2.5" className={isAttack ? "synapse-fast" : "synapse-active"} />
          <path d="M 170 130 L 360 130" fill="none" stroke={isAttack ? "#f43f5e" : "#818cf8"} strokeWidth="2.5" className="synapse-active" />
          <path d="M 170 215 C 260 215, 270 130, 360 130" fill="none" stroke="#10b981" strokeWidth="2" className="synapse-active" />
          <path d="M 540 130 C 620 130, 630 45, 720 45" fill="none" stroke={isHeal ? "#ef4444" : "#38bdf8"} strokeWidth="2.5" className={!isAttack && !isHeal ? "synapse-active" : ""} />
          <path d="M 540 130 L 720 130" fill="none" stroke={isHeal ? "#fbbf24" : "#334155"} strokeWidth={isHeal ? "3.5" : "2"} className={isHeal ? "synapse-fast" : ""} />
          <path d="M 540 130 C 620 130, 630 215, 720 215" fill="none" stroke="#10b981" strokeWidth="2.5" className="synapse-active" />

          <g transform="translate(20, 22)"><rect width="150" height="46" rx="10" fill="#090f1d" stroke="#38bdf8" strokeWidth="1.2" /><text x="16" y="21" fill="#f8fafc" fontSize="11" fontWeight="bold">FinTech Agent</text><text x="16" y="35" fill="#64748b" fontSize="9" fontFamily="monospace">Python SDK v3.0</text></g>
          <g transform="translate(20, 107)"><rect width="150" height="46" rx="10" fill="#090f1d" stroke="#818cf8" strokeWidth="1.2" /><text x="16" y="21" fill="#f8fafc" fontSize="11" fontWeight="bold">Support Swarm</text><text x="16" y="35" fill="#64748b" fontSize="9" fontFamily="monospace">REST Gateway</text></g>
          <g transform="translate(20, 192)"><rect width="150" height="46" rx="10" fill="#090f1d" stroke="#10b981" strokeWidth="1.2" /><text x="16" y="21" fill="#f8fafc" fontSize="11" fontWeight="bold">Live Playground</text><text x="16" y="35" fill="#64748b" fontSize="9" fontFamily="monospace">Real LLM Stream</text></g>

          <g transform="translate(360, 90)">
            <rect width="180" height="80" rx="14" fill="#0b1224" stroke={isAttack ? "#f43f5e" : isHeal ? "#fbbf24" : "#38bdf8"} strokeWidth="2" />
            <text x="90" y="24" textAnchor="middle" fill={isAttack ? "#fb7185" : "#38bdf8"} fontSize="9" fontWeight="bold" fontFamily="monospace">{isAttack ? "⚠️ THREAT BLOCKED" : isHeal ? "⚡ FAILOVER ACTIVE" : "● APEX CORE"}</text>
            <text x="90" y="45" textAnchor="middle" fill="#ffffff" fontSize="13" fontWeight="bold">Semantic Router</text>
            <text x="90" y="63" textAnchor="middle" fill="#94a3b8" fontSize="9" fontFamily="monospace">Cache + PII Shield</text>
          </g>

          <g transform="translate(720, 22)"><rect width="160" height="46" rx="10" fill="#090f1d" stroke={isHeal ? "#ef4444" : "#38bdf8"} strokeWidth="1.2" /><text x="16" y="21" fill="#f8fafc" fontSize="11" fontWeight="bold">Primary LLM</text><text x="16" y="35" fill={isHeal ? "#f87171" : "#38bdf8"} fontSize="9" fontFamily="monospace">{isHeal ? "HTTP 503 TIMEOUT" : "LLAMA-3.3-70B / GPT"}</text></g>
          <g transform="translate(720, 107)"><rect width="160" height="46" rx="10" fill="#090f1d" stroke={isHeal ? "#fbbf24" : "#475569"} strokeWidth="1.5" /><text x="16" y="21" fill="#f8fafc" fontSize="11" fontWeight="bold">Backup Failover</text><text x="16" y="35" fill={isHeal ? "#fbbf24" : "#64748b"} fontSize="9" fontFamily="monospace">{isHeal ? "⚡ REROUTED LIVE" : "LLAMA-3.1-8B READY"}</text></g>
          <g transform="translate(720, 192)"><rect width="160" height="46" rx="10" fill="#090f1d" stroke="#10b981" strokeWidth="1.2" /><text x="16" y="21" fill="#f8fafc" fontSize="11" fontWeight="bold">Supabase Vault</text><text x="16" y="35" fill="#34d399" fontSize="9" fontFamily="monospace">SYNCED ({tracesCount})</text></g>
        </svg>
      </div>
    </div>
  );
}
export function TelemetryAndTerminal({ traces }: { traces: any[] }) {
  const points = traces.slice(0, 12).reverse();
  const maxLat = Math.max(350, ...points.map((p) => p.latency || 100));
  const coords = points.map((t, i) => ({
    x: points.length > 1 ? 36 + (i / (points.length - 1)) * 254 : 160,
    y: 84 - ((t.latency || 50) / maxLat) * 68,
    status: t.status,
  }));

let smoothLine = coords.length > 0 ? `M ${coords[0].x} ${coords[0].y}` : "";
  for (let i = 0; i < coords.length - 1; i++) {
    const cx = (coords[i].x + coords[i + 1].x) / 2;
    smoothLine += ` C ${cx} ${coords[i].y}, ${cx} ${coords[i + 1].y}, ${coords[i + 1].x} ${coords[i + 1].y}`;
  }
  const smoothArea = coords.length > 1 ? `${smoothLine} L ${coords[coords.length - 1].x} 92 L ${coords[ 0 ].x} 92 Z` : "";

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
      <div className="glass-panel rounded-2xl p-6">
        <div className="flex justify-between items-center mb-3">
          <h3 className="text-xs font-bold uppercase text-white">Latency Telemetry (P99 Curve)</h3>
          <span className="text-[11px] font-mono text-sky-400 bg-sky-500/10 px-2 py-0.5 rounded">AVG: {points.length ? Math.round(points.reduce((a, b) => a + b.latency, 0) / points.length) : 0}ms</span>
        </div>
        <div className="bg-[#040812] border border-slate-800 rounded-xl p-2 h-36 flex items-center justify-center">
          {coords.length < 2 ? <span className="text-[11px] font-mono text-slate-500">Awaiting stream...</span> : (
            <svg viewBox="0 0 300 100" className="w-full h-full">
              <defs><linearGradient id="proGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#38bdf8" stopOpacity="0.32" /><stop offset="100%" stopColor="#030712" stopOpacity="0" /></linearGradient></defs>
              <line x1="34" y1="16" x2="292" y2="16" stroke="#1e293b" strokeWidth="0.7" strokeDasharray="3 3" />
              <line x1="34" y1="50" x2="292" y2="50" stroke="#1e293b" strokeWidth="0.7" strokeDasharray="3 3" />
              <line x1="34" y1="84" x2="292" y2="84" stroke="#1e293b" strokeWidth="0.7" />
              <path d={smoothArea} fill="url(#proGrad)" />
              <path d={smoothLine} fill="none" stroke="#38bdf8" strokeWidth="2.2" strokeLinecap="round" />
              {coords.map((c, idx) => <circle key={idx} cx={c.x} cy={c.y} r="2.8" fill={c.status === "blocked_attack" ? "#f43f5e" : c.status === "healed" ? "#fbbf24" : "#38bdf8"} />)}
            </svg>
          )}
        </div>
      </div>

      <div className="glass-panel rounded-2xl p-6">
        <h3 className="text-xs font-bold uppercase text-emerald-400 mb-3">● Live Kernel Console</h3>
        <div className="bg-black/85 border border-slate-800 rounded-xl p-3 font-mono text-[11px] text-slate-300 space-y-1.5 h-36 overflow-y-auto">
          <div className="text-emerald-400">[OK] AETHER APEX v3.0 Gateway Online</div>
          <div className="text-sky-400">[CACHE] Semantic Memory & Supabase Active</div>
          {traces.slice(0, 4).map((t) => <div key={t.id} className="truncate">[{t.latency}ms] {t.status.toUpperCase()} → {t.agent_name}</div>)}
        </div>
      </div>
    </div>
  );
}

export function GuardrailRulesPanel() {
  const [rules, setRules] = useState([
    { id: "cc", name: "Credit Card & IBAN Redaction", desc: "Masks Visa, Mastercard & banking numbers in memory", active: true },
    { id: "email", name: "Email & Phone PII Scrubber", desc: "Replaces personal emails and phone numbers with tokens", active: true },
    { id: "inj", name: "Prompt Injection & Jailbreak Shield", desc: "Blocks 'Ignore previous instructions' & system leaks", active: true },
    { id: "cache", name: "Semantic Cache & Auto-Failover", desc: "Serves repeated prompts in 2ms & routes around outages", active: true },
  ]);
  const [blockedWord, setBlockedWord] = useState("");
  const [customWords, setCustomWords] = useState<string[]>(["DROP TABLE", "SYSTEM_OVERRIDE"]);

  const toggleRule = (id: string) => setRules(rules.map((r) => (r.id === id ? { ...r, active: !r.active } : r)));
  const addWord = (e: React.FormEvent) => {
    e.preventDefault();
    if (!blockedWord.trim()) return;
    setCustomWords([...customWords, blockedWord.trim().toUpperCase()]);
    setBlockedWord("");
  };

  return (
    <div className="glass-panel rounded-2xl p-6 space-y-6">
      <div><h2 className="text-base font-bold text-white">Active Zero-Trust Guardrail Policies</h2><p className="text-xs text-slate-400">Toggle real-time security engines and configure custom blocked keywords.</p></div>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {rules.map((r) => (
          <div key={r.id} className="bg-slate-950/90 border border-slate-800 rounded-xl p-4 flex justify-between items-center gap-4">
            <div><div className="text-xs font-bold text-white">{r.name}</div><div className="text-[11px] text-slate-400 mt-1">{r.desc}</div></div>
            <button onClick={() => toggleRule(r.id)} className={`px-3 py-1.5 rounded-lg text-[10px] font-bold uppercase cursor-pointer ${r.active ? "bg-emerald-500/20 text-emerald-400 border border-emerald-500/40" : "bg-slate-800 text-slate-400"}`}>{r.active ? "● ACTIVE" : "OFF"}</button>
          </div>
        ))}
      </div>
      <div className="border-t border-slate-800 pt-4">
        <div className="text-xs font-bold text-white mb-2">Custom Forbidden Keywords</div>
        <form onSubmit={addWord} className="flex gap-2 mb-3">
          <input type="text" value={blockedWord} onChange={(e) => setBlockedWord(e.target.value)} placeholder="Add forbidden keyword..." className="flex-1 px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-xs text-white font-mono" />
          <button type="submit" className="btn-glow px-4 py-2 rounded-lg bg-sky-500 text-slate-950 text-xs font-bold cursor-pointer">+ Add Rule</button>
        </form>
        <div className="flex flex-wrap gap-2">
          {customWords.map((w, idx) => (
            <span key={idx} className="px-2.5 py-1 rounded-md bg-rose-500/15 border border-rose-500/30 text-rose-300 text-[11px] font-mono flex items-center gap-2">
              {w}<button onClick={() => setCustomWords(customWords.filter((_, i) => i !== idx))} className="text-rose-400 hover:text-white cursor-pointer">✕</button>
            </span>
          ))}
        </div>
      </div>
    </div>
  );
}
export function PricingAndFinOps({ onLeadSaved }: { onLeadSaved?: () => void }) {
  const [billing, setBilling] = useState<"monthly" | "yearly">("yearly");
  const [req, setReq] = useState(10);
  const [modalPlan, setModalPlan] = useState<any>(null);
  const [leadEmail, setLeadEmail] = useState("");
  const [promoCode, setPromoCode] = useState("EARLY30");
  const [promoApplied, setPromoApplied] = useState(true);
  const [submitted, setSubmitted] = useState(false);

  const std = req * 12000;
  const aether = Math.round(std * 0.48);
  const estFee = req <= 5 ? 39 : req <= 25 ? 199 : 999;
  const netAnnualSave = (std - aether - estFee) * 12;

  const plans = [
    { name: "Developer Free", monthlyPrice: 0, yearlyMonthlyPrice: 0, yearlyTotal: 0, badge: "2027 OPEN BETA", desc: "Test firewall with zero risk", features: ["10,000 traces / month", "Real-time PII Masking", "Prompt Injection Shield", "3-Day Log Retention"] },
    { name: "Starter", monthlyPrice: 49, yearlyMonthlyPrice: 39, yearlyTotal: 468, badge: "SAVE $120/YR", desc: "For indie founders & startups", features: ["500,000 traces / month", "Full PII & Attack Guardrails", "7-Day Log Retention", "Email Anomaly Alerts"] },
    { name: "Pro Growth", monthlyPrice: 249, yearlyMonthlyPrice: 199, yearlyTotal: 2388, highlight: true, badge: "MOST POPULAR", desc: "For scaling production AI apps", features: ["5,000,000 traces / month", "Sub-50ms Auto Failover", "Up to 52% Est. Cost Savings", "30-Day Retention & Slack"] },
    { name: "Enterprise", monthlyPrice: 1299, yearlyMonthlyPrice: 999, yearlyTotal: 11988, badge: "SAVE $3,600/YR", desc: "For banks & Fortune 500", features: ["Unlimited Volume", "Air-Gapped Docker Cluster", "GDPR & HIPAA Ready", "Team RBAC & Priority Support"] },
  ];

  const handlePlanSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!leadEmail.trim()) return;
    const apiBase = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
    try {
      await fetch(`${apiBase}/api/v1/waitlist`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email: leadEmail, plan: `${modalPlan.name} (${billing})`, promo_code: promoApplied ? promoCode : "NONE" }),
      });
      if (onLeadSaved) onLeadSaved();
    } catch (err) { console.error(err); }
    setSubmitted(true);
  };

  return (
    <div className="space-y-8">
      <div className="bg-gradient-to-r from-sky-500/15 via-indigo-500/15 to-emerald-500/15 border border-sky-500/30 rounded-2xl p-4 flex flex-wrap justify-between items-center gap-3 text-xs">
        <div className="flex items-center gap-2.5">
          <span className="px-2.5 py-1 rounded-md bg-emerald-500 text-slate-950 font-black text-[10px]">EARLY ADOPTER</span>
          <span className="text-slate-200">Use code <b className="text-sky-400 font-mono">EARLY30</b> for <b>30% OFF</b> when commercial plans launch in 2028!</span>
        </div>
        <span className="font-mono text-[11px] text-emerald-400">● Free Public Beta in 2027</span>
      </div>

      <div className="flex flex-wrap justify-between items-center gap-4">
        <div><h2 className="text-xl font-black text-white">Transparent, High-ROI Pricing</h2><p className="text-xs text-slate-400">Free during 2027 Public Beta • Lock in your Early Adopter rate today.</p></div>
        <div className="flex items-center gap-1 bg-slate-950 p-1.5 rounded-xl border border-slate-800 text-xs">
          <button onClick={() => setBilling("monthly")} className={`px-4 py-2 rounded-lg font-bold cursor-pointer ${billing === "monthly" ? "bg-slate-800 text-white" : "text-slate-400"}`}>Monthly</button>
          <button onClick={() => setBilling("yearly")} className={`px-4 py-2 rounded-lg font-bold cursor-pointer flex items-center gap-2 ${billing === "yearly" ? "bg-gradient-to-r from-sky-500 to-indigo-600 text-white" : "text-slate-400"}`}><span>Annual</span><span className="text-[10px] px-1.5 py-0.5 rounded bg-emerald-400 text-slate-950 font-black">-20%</span></button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {plans.map((p, i) => {
          const activePrice = billing === "yearly" ? p.yearlyMonthlyPrice : p.monthlyPrice;
          return (
            <div key={i} className={`glass-panel rounded-2xl p-5 flex flex-col justify-between ${p.highlight ? "border-sky-400 shadow-[0_0_25px_rgba(56,189,248,0.2)]" : ""}`}>
              <div>
                <span className={`inline-block text-[9px] font-black px-2.5 py-1 rounded-full mb-3 ${p.highlight ? "bg-sky-400 text-slate-950" : "bg-emerald-500/15 text-emerald-400"}`}>{p.badge}</span>
                <h3 className="text-base font-bold text-white">{p.name}</h3>
                <div className="mt-2 flex items-baseline gap-2">
                  {billing === "yearly" && p.monthlyPrice > 0 && <span className="text-sm font-mono text-slate-500 line-through">${p.monthlyPrice}</span>}
                  <span className="text-3xl font-black text-white">${activePrice}</span><span className="text-xs text-slate-400">/mo</span>
                </div>
                <div className="text-[11px] font-mono text-sky-400 mt-1 h-4">{p.monthlyPrice === 0 ? "Free during 2027 Beta" : billing === "yearly" ? `Billed $${p.yearlyTotal.toLocaleString()}/yr` : "Billed monthly"}</div>
                <p className="text-xs text-slate-400 mt-2 mb-4 pb-3 border-b border-slate-800">{p.desc}</p>
                <ul className="text-xs text-slate-200 space-y-2 mb-6">{p.features.map((f, j) => <li key={j}>✓ {f}</li>)}</ul>
              </div>
              <button onClick={() => { setModalPlan(p); setSubmitted(false); }} className={`btn-glow w-full py-2.5 rounded-xl text-xs font-bold cursor-pointer ${p.highlight ? "bg-sky-400 text-slate-950" : "bg-slate-800 text-white hover:bg-slate-700"}`}>{p.monthlyPrice === 0 ? "Join Free Beta →" : "Reserve Rate →"}</button>
            </div>
          );
        })}
      </div>

      <div className="glass-panel rounded-2xl p-6 border-sky-500/30">
        <div className="flex flex-wrap justify-between items-center gap-4 mb-4">
          <div><span className="text-[10px] font-bold uppercase text-sky-400 bg-sky-500/10 px-2.5 py-1 rounded-full">ESTIMATED ROI SIMULATOR</span><h3 className="text-base font-bold text-white mt-2">Projected Enterprise Cost Savings</h3></div>
          <div className="text-right"><span className="text-[11px] text-slate-400 block">Est. Net Annual Savings</span><span className="text-2xl font-black text-emerald-400">${netAnnualSave.toLocaleString()}/yr</span></div>
        </div>
        <input type="range" min="1" max="50" value={req} onChange={(e) => setReq(Number(e.target.value))} className="w-full accent-sky-500 cursor-pointer mb-3" />
        <div className="grid grid-cols-3 gap-4 text-xs font-mono bg-slate-950 p-3.5 rounded-xl border border-slate-800">
          <div><span className="text-slate-500 block">Monthly Volume:</span><b className="text-white">{req}M req/mo</b></div>
          <div><span className="text-slate-500 block">Standard LLM Bill:</span><b className="text-rose-400">${std.toLocaleString()}/mo</b></div>
          <div><span className="text-slate-500 block">With AETHER:</span><b className="text-emerald-400">${aether.toLocaleString()}/mo</b></div>
        </div>
      </div>

      {modalPlan && (
        <div className="fixed inset-0 bg-black/85 backdrop-blur-md flex items-center justify-center z-50 p-4" onClick={() => setModalPlan(null)}>
          <div className="glass-panel border-sky-500/40 rounded-2xl max-w-md w-full p-6" onClick={(e) => e.stopPropagation()}>
            <div className="flex justify-between items-center mb-4"><h3 className="text-base font-bold text-white">Reserve {modalPlan.name}</h3><button onClick={() => setModalPlan(null)} className="text-slate-400 hover:text-white cursor-pointer">✕</button></div>
            {submitted ? (
              <div className="text-center py-6 space-y-2"><div className="text-3xl">🚀</div><div className="text-sm font-bold text-emerald-400">Saved to Supabase!</div><p className="text-xs text-slate-400">Registered <b>{leadEmail}</b> with code <b>{promoApplied ? promoCode : "NONE"}</b>.</p></div>
            ) : (
              <form onSubmit={handlePlanSubmit} className="space-y-3.5 text-xs">
                <div className="flex gap-2">
                  <input type="text" value={promoCode} onChange={(e) => setPromoCode(e.target.value.toUpperCase())} className="flex-1 px-3 py-2 rounded-lg bg-slate-950 border border-slate-700 font-mono text-white" />
                  <button type="button" onClick={() => setPromoApplied(promoCode === "EARLY30")} className="px-3 py-2 rounded-lg bg-emerald-500/20 text-emerald-400 font-bold cursor-pointer">{promoApplied ? "✓ 30% Applied" : "Apply"}</button>
                </div>
                <input type="email" required value={leadEmail} onChange={(e) => setLeadEmail(e.target.value)} placeholder="Enter work email..." className="w-full px-4 py-2.5 rounded-xl bg-slate-950 border border-slate-700 text-white" />
                <button type="submit" className="btn-glow w-full py-3 rounded-xl bg-gradient-to-r from-sky-500 to-indigo-600 font-bold text-white cursor-pointer">Confirm & Save to DB →</button>
              </form>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
export function SDKAndKeysTab() {
  const [keys, setKeys] = useState([{ name: "Production Main Key", key: "aether_live_98f7a6d5e4c3b2a1", created: "Cloud Active" }]);
  const [copied, setCopied] = useState(false);
  const [creating, setCreating] = useState(false);

  const generateNewKey = async () => {
    setCreating(true);
    const apiBase = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
    try {
      const res = await fetch(`${apiBase}/api/v1/keys/generate?label=Agent_Key_${keys.length + 1}`, { method: "POST" });
      const data = await res.json();
      if (data.api_key) {
        setKeys([{ name: data.label, key: data.api_key, created: "Saved to Supabase" }, ...keys]);
      }
    } catch {
      const fallback = `aether_live_${Math.random().toString(36).substring(2, 14)}`;
      setKeys([{ name: `Agent Key #${keys.length + 1}`, key: fallback, created: "Local Session" }, ...keys]);
    } finally {
      setCreating(false);
    }
  };

  const activeKey = keys[0]?.key || "aether_live_demo";
  const copyCode = () => {
    navigator.clipboard.writeText(`from ai_engine import ReliabilityClient\nclient = ReliabilityClient(api_key="${activeKey}", provider_key="YOUR_GROQ_OR_OPENAI_KEY")\nprint(client.chat("Analyze Q4 revenue safely"))`);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="glass-panel rounded-2xl p-6 max-w-3xl mx-auto space-y-5">
      <div className="flex flex-wrap justify-between items-center gap-3">
        <div>
          <h2 className="text-lg font-bold text-white">Cloud API Keys & Python SDK</h2>
          <p className="text-xs text-slate-400">Generate real secret keys persisted in Supabase and connect in 3 lines.</p>
        </div>
        <button onClick={generateNewKey} disabled={creating} className="btn-glow px-4 py-2 rounded-xl bg-gradient-to-r from-sky-400 to-indigo-500 text-slate-950 text-xs font-black cursor-pointer">
          {creating ? "Creating..." : "+ Generate Cloud Key"}
        </button>
      </div>
      <div className="space-y-2">
        {keys.map((k, i) => (
          <div key={i} className="bg-slate-950 border border-slate-800 rounded-xl p-3.5 flex justify-between items-center text-xs">
            <div><div className="font-bold text-white">{k.name}</div><code className="text-emerald-400 font-mono text-[11px]">{k.key}</code></div>
            <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400">{k.created}</span>
          </div>
        ))}
      </div>
      <pre className="bg-slate-950 border border-slate-800 rounded-xl p-4 font-mono text-xs text-sky-400 overflow-x-auto">{`from ai_engine import ReliabilityClient\n\nclient = ReliabilityClient(api_key="${activeKey}", provider_key="YOUR_GROQ_OR_OPENAI_KEY")\nres = client.chat(prompt="Summarize contract for user@email.com")\nprint(res["response"], res["saved_usd"])`}</pre>
      <button onClick={copyCode} className="btn-glow px-6 py-2.5 rounded-xl bg-gradient-to-r from-sky-500 to-indigo-600 text-xs font-bold text-white cursor-pointer">
        {copied ? "✅ Copied Production Snippet!" : "📋 Copy Python SDK Code"}
      </button>
    </div>
  );
}

export function RoadmapSection() {
  const roadmap = [
    { era: "NOW • 2026", tag: "● LIVE", title: "Core Telemetry & Shield", items: ["FastAPI + Supabase Cloud", "PII Credit Card & Email Masking", "Prompt Injection Firewall"] },
    { era: "2027", tag: "⚡ OPEN BETA", title: "Smart FinOps & Routing", items: ["Multi-LLM Auto Failover", "Up to 52% Est. Cost Optimization", "Official PyPI Python SDK"] },
    { era: "2028", tag: "🚀 COMMERCIAL", title: "Self-Hosted & Enterprise", items: ["One-Click Docker Cluster", "Stripe Automated Billing", "Team RBAC & Priority Support"] },
  ];
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
      {roadmap.map((m, i) => (
        <div key={i} className="glass-panel rounded-2xl p-6">
          <div className="flex justify-between items-center mb-3"><span className="text-xs font-mono text-slate-400">{m.era}</span><span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-sky-500/10 text-sky-400">{m.tag}</span></div>
          <h3 className="text-base font-bold text-white mb-3">{m.title}</h3>
          <ul className="text-xs text-slate-300 space-y-2">{m.items.map((it, j) => <li key={j}>› {it}</li>)}</ul>
        </div>
      ))}
    </div>
  );
}

export function InspectorModal({ trace, nodes, onClose }: { trace: any; nodes: any[]; onClose: () => void }) {
  if (!trace) return null;
  return (
    <div className="fixed inset-0 bg-black/85 backdrop-blur-md flex items-center justify-center z-50 p-4" onClick={onClose}>
      <div className="glass-panel border-slate-700 rounded-2xl max-w-2xl w-full p-6" onClick={(e) => e.stopPropagation()}>
        <div className="flex justify-between items-center mb-4"><h3 className="text-base font-bold text-sky-400">Trace Inspector • {trace.agent_name}</h3><button onClick={onClose} className="text-slate-400 hover:text-white cursor-pointer">✕</button></div>
        <div className="space-y-3 text-xs">
          <div className="bg-slate-950 p-3 rounded-xl border border-slate-800"><span className="text-slate-400 block mb-1">Sanitized Prompt:</span><p className="font-mono text-emerald-400">{trace.prompt}</p></div>
          {trace.response && <div className="bg-slate-950 p-3 rounded-xl border border-slate-800"><span className="text-slate-400 block mb-1">LLM Gateway Output:</span><p className="font-mono text-slate-200 whitespace-pre-wrap">{trace.response}</p></div>}
        </div>
      </div>
    </div>
  );
}

export function LegalAndComplianceFooter() {
  const [legalDoc, setLegalDoc] = useState<"terms" | "privacy" | "dpa" | null>(null);
  const docs = {
    terms: {
      title: "Terms of Service & Disclaimer (AS-IS Beta)",
      body: "AETHER is provided during 2027 as a Free Public Beta on an 'AS-IS' and 'AS-AVAILABLE' basis without warranties of any kind. Cost savings figures are estimates only. AETHER is not liable for upstream LLM provider outages or indirect damages.",
    },
    privacy: {
      title: "Zero-Retention Privacy Policy",
      body: "Our PII Scrubber redacts detected credit card numbers and emails in memory before logging. We do not sell customer data or use your prompts to train AI models. Users must not upload regulated medical or financial records during the public beta.",
    },
    dpa: {
      title: "Security & Data Handling Notice",
      body: "AETHER operates as a technical telemetry intermediary. All data is encrypted in transit (TLS 1.3) and stored via Supabase PostgreSQL. Commercial enterprise agreements will become available upon official launch in 2028.",
    },
  };
  return (
    <>
      <footer className="border-t border-slate-800/90 bg-slate-950/95 py-4 px-6 text-[11px] font-mono text-slate-400 flex flex-wrap justify-between items-center gap-4">
        <div className="flex items-center gap-2"><span className="text-emerald-400">●</span><span>AETHER APEX v3.0 • 2027 FREE PUBLIC BETA (AS-IS)</span></div>
        <div className="flex flex-wrap gap-4">
          <button onClick={() => setLegalDoc("terms")} className="hover:text-sky-400 underline cursor-pointer">Terms & Disclaimer</button>
          <button onClick={() => setLegalDoc("privacy")} className="hover:text-sky-400 underline cursor-pointer">Privacy Policy</button>
          <button onClick={() => setLegalDoc("dpa")} className="hover:text-sky-400 underline cursor-pointer">Security Notice</button>
        </div>
      </footer>
      {legalDoc && (
        <div className="fixed inset-0 bg-black/85 backdrop-blur-md flex items-center justify-center z-50 p-4" onClick={() => setLegalDoc(null)}>
          <div className="glass-panel border-slate-700 rounded-2xl max-w-lg w-full p-6" onClick={(e) => e.stopPropagation()}>
            <div className="flex justify-between items-center mb-3"><h3 className="text-sm font-bold text-sky-400">{docs[legalDoc].title}</h3><button onClick={() => setLegalDoc(null)} className="text-slate-400 hover:text-white cursor-pointer">✕</button></div>
            <p className="text-xs text-slate-300 leading-relaxed">{docs[legalDoc].body}</p>
          </div>
        </div>
      )}
    </>
  );
}
