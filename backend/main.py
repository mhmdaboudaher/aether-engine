import os
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from supabase import create_client, Client
from dotenv import load_dotenv
from security import process_security_guardrails

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

app = FastAPI(title="AETHER // AI Reliability Engine API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class StepItem(BaseModel):
    node_name: str
    node_type: str
    status: str
    details: Optional[str] = None
    step_order: int

class TraceCreate(BaseModel):
    agent_name: str
    status: str
    latency: int
    cost: float
    prompt: str
    response: Optional[str] = None
    error_message: Optional[str] = None
    steps: Optional[List[StepItem]] = []

class LeadCreate(BaseModel):
    email: str
    plan: str
    promo_code: Optional[str] = None

@app.get("/")
def health_check():
    return {"status": "online", "engine": "AETHER v1.0"}

@app.post("/api/v1/traces")
def create_trace(trace: TraceCreate):
    try:
        clean_prompt, is_attack, security_note = process_security_guardrails(trace.prompt)
        final_status = "blocked_attack" if is_attack else trace.status
        final_error = f"{security_note} | {trace.error_message or ''}".strip(" |") if security_note else trace.error_message

        res = supabase.table("traces").insert({
            "agent_name": trace.agent_name,
            "status": final_status,
            "latency": trace.latency,
            "cost": trace.cost,
            "prompt": clean_prompt,
            "response": "Blocked by AETHER Zero-Trust Firewall." if is_attack else trace.response,
            "error_message": final_error
        }).execute()

        trace_id = res.data[0]["id"]
        if trace.steps:
            nodes_data = [{
                "trace_id": trace_id,
                "node_name": s.node_name,
                "node_type": s.node_type,
                "status": s.status,
                "details": s.details,
                "step_order": s.step_order
            } for s in trace.steps]
            supabase.table("graph_nodes").insert(nodes_data).execute()

        return {"status": "saved", "trace_id": trace_id, "final_status": final_status}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/traces")
def get_traces():
    try:
        traces_res = supabase.table("traces").select("*").order("created_at", desc=True).limit(50).execute()
        nodes_res = supabase.table("graph_nodes").select("*").order("step_order", desc=False).execute()
        return {"traces": traces_res.data, "nodes": nodes_res.data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/waitlist")
def register_waitlist(lead: LeadCreate):
    try:
        supabase.table("traces").insert({
            "agent_name": f"NEW_LEAD // {lead.plan}",
            "status": "success",
            "latency": 12,
            "cost": 0.0,
            "prompt": f"Waitlist Signup: {lead.email} | Promo: {lead.promo_code or 'NONE'}",
            "response": "Registered for 2027 Free Beta & 2028 Early Adopter Discount."
        }).execute()
        return {"status": "registered", "email": lead.email}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
