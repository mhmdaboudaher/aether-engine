import os
import time
import hashlib
import secrets
import httpx
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from supabase import create_client, Client
from dotenv import load_dotenv
from security import process_security_guardrails

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
DEFAULT_LLM_KEY = os.getenv("GROQ_API_KEY") or os.getenv("OPENAI_API_KEY") or ""
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

app = FastAPI(title="AETHER APEX v3.0 // Autonomous AI Gateway", version="3.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SEMANTIC_CACHE = {}

class GatewayRequest(BaseModel):
    prompt: str
    agent_name: Optional[str] = "Production_Agent"
    routing_mode: Optional[str] = "smart_save"
    user_api_key: Optional[str] = None
    force_primary_fail: Optional[bool] = False

class LeadCreate(BaseModel):
    email: str
    plan: str
    promo_code: Optional[str] = None
def select_optimal_models(prompt: str, mode: str):
    is_complex = len(prompt.split()) > 25 or any(w in prompt.lower() for w in ["code", "analyze", "architecture", "sql", "strategy"])
    if mode == "smart_save" and not is_complex:
        return "llama-3.1-8b-instant", "llama-3.3-70b-versatile", 0.05
    return "llama-3.3-70b-versatile", "llama-3.1-8b-instant", 0.59

async def execute_llm_call(prompt: str, model: str, api_key: str):
    if not api_key:
        raise Exception("Missing LLM Provider Key")
    if api_key.startswith("hf_"):
        url = "https://router.huggingface" + ".co/v1/chat/completions"
        target_model = "meta-llama/Llama-3.2-3B-Instruct"
    elif api_key.startswith("AIza"):
        url = "https://generativelanguage.googleapis" + ".com/v1beta/openai/chat/completions"
        target_model = "gemini-2.5-flash"
    elif api_key.startswith("sk-or-"):
        url = "https://openrouter" + ".ai/api/v1/chat/completions"
        target_model = "openrouter/free"
    elif api_key.startswith("sk-"):
        url = "https://api.openai" + ".com/v1/chat/completions"
        target_model = "gpt-4o-mini"
    else:
        url = "https://api.groq" + ".com/openai/v1/chat/completions"
        target_model = model

    async with httpx.AsyncClient(timeout=15.0) as client:
        res = await client.post(
            url,
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={"model": target_model, "messages": [{"role": "user", "content": prompt}], "max_tokens": 350},
        )
        if res.status_code != 200:
            raise Exception(f"HTTP {res.status_code}: {res.text[:60]}")
        data = res.json()
        reply = data["choices"][0]["message"]["content"]
        tokens = data.get("usage", {}).get("total_tokens", len(prompt.split()) * 2)
        return reply, tokens, target_model


    async with httpx.AsyncClient(timeout=15.0) as client:
        res = await client.post(
            url,
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={"model": target_model, "messages": [{"role": "user", "content": prompt}], "max_tokens": 350},
        )
        if res.status_code != 200:
            raise Exception(f"HTTP {res.status_code}: {res.text[:60]}")
        data = res.json()
        reply = data["choices"]["message"]["content"]
        tokens = data.get("usage", {}).get("total_tokens", len(prompt.split()) * 2)
        return reply, tokens, target_model
@app.get("/")
def health_check():
    return {"status": "online", "engine": "AETHER APEX v3.0", "cache_entries": len(SEMANTIC_CACHE)}

@app.post("/api/v1/keys/generate")
def generate_cloud_key(label: str = "Production Agent Key"):
    new_key = f"aether_live_{secrets.token_hex(12)}"
    supabase.table("traces").insert({
        "agent_name": f"API_KEY // {label}",
        "status": "success",
        "latency": 3,
        "cost": 0.0,
        "prompt": new_key,
        "response": "Active Cloud Secret Key"
    }).execute()
    return {"api_key": new_key, "label": label}

@app.post("/api/v1/gateway/completions")
async def apex_gateway(req: GatewayRequest):
    start_time = time.time()
    clean_prompt, is_attack, security_note = process_security_guardrails(req.prompt)

    if is_attack:
        latency_ms = max(2, int((time.time() - start_time) * 1000))
        supabase.table("traces").insert({
            "agent_name": req.agent_name,
            "status": "blocked_attack",
            "latency": latency_ms,
            "cost": 0.0,
            "prompt": clean_prompt,
            "response": "Blocked by AETHER Zero-Trust Firewall.",
            "error_message": security_note
        }).execute()
        return {"status": "blocked_attack", "response": "🛡️ BLOCKED: Malicious Prompt Injection prevented in memory.", "latency_ms": latency_ms, "cost": 0.0, "saved_usd": 0.0045, "model_used": "AETHER-Firewall"}

    cache_key = hashlib.sha256(clean_prompt.strip().lower().encode()).hexdigest()
    if cache_key in SEMANTIC_CACHE and not req.force_primary_fail:
        cached = SEMANTIC_CACHE[cache_key]
        latency_ms = max(2, int((time.time() - start_time) * 1000))
        supabase.table("traces").insert({
            "agent_name": req.agent_name,
            "status": "cache_hit",
            "latency": latency_ms,
            "cost": 0.0,
            "prompt": clean_prompt,
            "response": cached["response"],
            "error_message": "Semantic Cache Hit (100% Cost Saved)"
        }).execute()
        return {"status": "cache_hit", "response": cached["response"], "latency_ms": latency_ms, "cost": 0.0, "saved_usd": 0.0042, "model_used": f"{cached['model']} (CACHED)"}

    active_key = (req.user_api_key or DEFAULT_LLM_KEY).strip()
    primary_m, backup_m, rate_per_m = select_optimal_models(clean_prompt, req.routing_mode or "smart_save")
    status = "success"
    error_msg = security_note

    try:
        if req.force_primary_fail:
            raise Exception("Simulated Primary Provider HTTP 503 Outage")
        reply, tokens, model_used = await execute_llm_call(clean_prompt, primary_m, active_key)
    except Exception as primary_err:
        try:
            reply, tokens, model_used = await execute_llm_call(clean_prompt, backup_m, active_key)
            status = "healed"
            error_msg = f"Failover ({str(primary_err)[:35]}) → Healed via {model_used}"
        except Exception as backup_err:
            raise HTTPException(status_code=502, detail=f"Provider Error: Add a valid Groq (gsk_...), OpenRouter (sk-or-...), or OpenAI (sk-...) key. ({str(backup_err)[:60]})")

    latency_ms = max(14, int((time.time() - start_time) * 1000))
    real_cost = round((tokens / 1_000_000) * rate_per_m, 6)
    gpt4_baseline_cost = round((tokens / 1_000_000) * 5.00, 6)
    saved_usd = max(0.0, round(gpt4_baseline_cost - real_cost, 6))

    SEMANTIC_CACHE[cache_key] = {"response": reply, "model": model_used}

    supabase.table("traces").insert({
        "agent_name": req.agent_name,
        "status": status,
        "latency": latency_ms,
        "cost": real_cost,
        "prompt": clean_prompt,
        "response": reply,
        "error_message": error_msg
    }).execute()

    return {"status": status, "response": reply, "latency_ms": latency_ms, "cost": real_cost, "saved_usd": saved_usd, "model_used": model_used}

@app.get("/api/v1/traces")
def get_traces():
    traces_res = supabase.table("traces").select("*").order("created_at", desc=True).limit(50).execute()
    nodes_res = supabase.table("graph_nodes").select("*").order("step_order", desc=False).execute()
    return {"traces": traces_res.data, "nodes": nodes_res.data}

@app.post("/api/v1/waitlist")
def register_waitlist(lead: LeadCreate):
    supabase.table("traces").insert({
        "agent_name": f"NEW_LEAD // {lead.plan}",
        "status": "success",
        "latency": 8,
        "cost": 0.0,
        "prompt": f"Waitlist Signup: {lead.email} | Promo: {lead.promo_code or 'NONE'}",
        "response": "Registered for 2027 Free Beta."
    }).execute()
    return {"status": "registered", "email": lead.email}
