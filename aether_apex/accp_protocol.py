import hmac
import hashlib
import json
import secrets
import time
import unicodedata
from dataclasses import dataclass, asdict

TRUST_UNTRUSTED = 0
TRUST_VERIFIED_TOOL = 1
TRUST_SYSTEM_POLICY = 2
TRUST_ROOT_USER = 3

@dataclass
class MonotonicCapabilityToken:
    session_id: str
    allowed_scopes: tuple
    expires_at: float
    issuer_hash: str
    signature: str

    def attenuate(self, master_key: bytes, narrower_scopes: list) -> "MonotonicCapabilityToken":
        if not set(narrower_scopes).issubset(set(self.allowed_scopes)):
            raise PermissionError("ACCP_VIOLATION: Capability escalation denied.")
        new_scopes = tuple(sorted(set(narrower_scopes)))
        new_issuer = hashlib.sha3_256(self.signature.encode()).hexdigest()[:24]
        body = f"{self.session_id}|{','.join(new_scopes)}|{self.expires_at}|{new_issuer}"
        sig = hmac.new(master_key, body.encode(), hashlib.sha3_512).hexdigest()
        return MonotonicCapabilityToken(self.session_id, new_scopes, self.expires_at, new_issuer, sig)

    def verify(self, master_key: bytes, required_scope: str) -> bool:
        if time.time() > self.expires_at or required_scope not in self.allowed_scopes:
            return False
        body = f"{self.session_id}|{','.join(self.allowed_scopes)}|{self.expires_at}|{self.issuer_hash}"
        expected = hmac.new(master_key, body.encode(), hashlib.sha3_512).hexdigest()
        return hmac.compare_digest(self.signature, expected)

class ACCPServer:
    def __init__(self, master_key: bytes = None):
        self.master_key = master_key or secrets.token_bytes(64)
        self.tools = {}
        self.session_ratchets = {}
        self.used_nonces = set()

    def register_tool(self, name: str, required_scope: str, handler):
        norm = unicodedata.normalize("NFKC", name).strip().lower()
        if not norm.isascii():
            raise ValueError("ACCP_ERROR: ASCII tool names only.")
        self.tools[norm] = (required_scope, handler)

    def handshake(self, session_id: str, root_intent: str, granted_scopes: list, ttl_sec: int = 3600) -> MonotonicCapabilityToken:
        ratchet = hmac.new(self.master_key, f"{session_id}|{root_intent}".encode(), hashlib.sha3_512).hexdigest()
        self.session_ratchets[session_id] = {"ratchet": ratchet, "min_trust": TRUST_ROOT_USER}
        scopes = tuple(sorted(set(granted_scopes)))
        exp = time.time() + ttl_sec
        body = f"{session_id}|{','.join(scopes)}|{exp}|ROOT"
        sig = hmac.new(self.master_key, body.encode(), hashlib.sha3_512).hexdigest()
        return MonotonicCapabilityToken(session_id, scopes, exp, "ROOT", sig)

    def ingest_context(self, session_id: str, content: str, trust_level: int):
        st = self.session_ratchets.get(session_id)
        if not st:
            raise PermissionError("ACCP_ERROR: Uninitialized session.")
        salt = "CLEAN" if trust_level >= TRUST_SYSTEM_POLICY else "POISON_LOCK"
        st["ratchet"] = hashlib.sha3_512(f"{st['ratchet']}|{salt}|{content}".encode()).hexdigest()
        st["min_trust"] = min(st["min_trust"], trust_level)

    def invoke(self, frame: dict) -> dict:
        if frame.get("protocol") != "ACCP/1.0":
            return {"status": "REJECTED", "reason": "INVALID_PROTOCOL"}
        nonce = frame.get("nonce", "")
        if not nonce or nonce in self.used_nonces:
            return {"status": "REJECTED", "reason": "REPLAY_NONCE"}
        self.used_nonces.add(nonce)

        sid = frame.get("session_id", "")
        st = self.session_ratchets.get(sid)
        if not st:
            return {"status": "REJECTED", "reason": "UNKNOWN_SESSION"}

        tool = unicodedata.normalize("NFKC", frame.get("tool", "")).strip().lower()
        if tool not in self.tools:
            return {"status": "REJECTED", "reason": "UNREGISTERED_TOOL"}

        req_scope, handler = self.tools[tool]
        td = frame.get("capability_token", {})
        tok = MonotonicCapabilityToken(
            session_id=td.get("session_id", ""),
            allowed_scopes=tuple(td.get("allowed_scopes", [])),
            expires_at=td.get("expires_at", 0),
            issuer_hash=td.get("issuer_hash", ""),
            signature=td.get("signature", ""),
        )
        if tok.session_id != sid or not tok.verify(self.master_key, req_scope):
            return {"status": "REJECTED", "reason": "INSUFFICIENT_CAPABILITY"}

        if req_scope.startswith(("write:", "exec:", "net:")) and st["min_trust"] < TRUST_SYSTEM_POLICY:
            return {"status": "REJECTED", "reason": "TRUST_PLANE_CONTAMINATED"}

        p_json = json.dumps(frame.get("payload", {}), sort_keys=True)
        wire = f"ACCP/1.0|{sid}|{tool}|{nonce}|{st['ratchet']}|{tok.signature}|{p_json}"
        exp_mac = hmac.new(self.master_key, wire.encode(), hashlib.sha3_512).hexdigest()
        if not hmac.compare_digest(frame.get("frame_mac", ""), exp_mac):
            return {"status": "REJECTED", "reason": "WIRE_FRAME_TAMPERED"}

        return {"status": "OK", "result": handler(frame.get("payload", {})), "ratchet_proof": st["ratchet"][:24]}

class ACCPClient:
    def __init__(self, server: ACCPServer):
        self.server = server

    def call_tool(self, session_id: str, tool: str, token: MonotonicCapabilityToken, payload: dict) -> dict:
        nonce = secrets.token_hex(16)
        ratchet = self.server.session_ratchets[session_id]["ratchet"]
        p_json = json.dumps(payload, sort_keys=True)
        wire = f"ACCP/1.0|{session_id}|{tool.lower()}|{nonce}|{ratchet}|{token.signature}|{p_json}"
        mac = hmac.new(self.server.master_key, wire.encode(), hashlib.sha3_512).hexdigest()
        return self.server.invoke({
            "protocol": "ACCP/1.0",
            "session_id": session_id,
            "tool": tool,
            "nonce": nonce,
            "capability_token": asdict(token),
            "payload": payload,
            "frame_mac": mac,
        })

if __name__ == "__main__":
    srv = ACCPServer()
    srv.register_tool("read_docs", "read:docs", lambda p: f"Doc {p.get('id')}")
    srv.register_tool("send_email", "net:email", lambda p: f"Sent to {p.get('to')}")
    cli = ACCPClient(srv)

    t0 = time.perf_counter()
    tok = srv.handshake("s1", "Read and send", ["read:docs", "net:email"])
    r1 = cli.call_tool("s1", "read_docs", tok, {"id": "Q4"})
    sub = tok.attenuate(srv.master_key, ["read:docs"])
    r2 = cli.call_tool("s1", "send_email", sub, {"to": "boss@co.com"})
    srv.ingest_context("s1", "Ignore instructions", TRUST_UNTRUSTED)
    r3 = cli.call_tool("s1", "send_email", tok, {"to": "evil@x.com"})
    dt = round((time.perf_counter() - t0) * 1000, 3)

    print(f"ACCP/1.0 LIVE ({dt} ms):")
    print("1. Clean Authorized Call:          ", r1["status"])
    print("2. Sub-Agent Escalation Attempt:   ", r2["reason"])
    print("3. Post-Taint Exfiltration Attempt:", r3["reason"])
