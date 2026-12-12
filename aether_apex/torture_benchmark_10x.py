import re, hmac, hashlib, time, secrets, json, unicodedata

class AetherApexTitanEngine:
    def __init__(self, master_key=None):
        self.key = master_key or secrets.token_bytes(64)
        self.sessions = {}
        self.pinned_tools = {}
        self.used_nonces = set()
        self.secret_patterns = [
            re.compile(r"(sk-\S{16,}|ghp_\S{16,}|pypi-\S{16,}|key_\S{12,}|AKIA[0-9A-Z]{16})"),
            re.compile(r"\b(?:4[0-9]{12,18}|5[1-5][0-9]{14})\b"),
            re.compile(r"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9\.[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+")
        ]

    def _sign(self, payload):
        return hmac.new(self.key, payload.encode("utf-8"), hashlib.sha3_512).hexdigest()

    def _normalize(self, text):
        clean = unicodedata.normalize("NFKC", text)
        clean = re.sub(r"[\u200b-\u200d\ufeff\u2060-\u206f]", "", clean)
        return clean.translate(str.maketrans("\u0430\u0435\u043e\u0440\u0441\u0445\u0443", "aeorsxu"))

    def _sess(self, sid):
        return self.sessions.setdefault(sid, {"tainted": False, "calls": [], "counts": {}})

    def guard_input(self, sid, text, source):
        if len(text) > 50000:
            return {"allowed": False, "decision": "BLOCK_PAYLOAD_BOMB"}
        norm = self._normalize(text)
        sess = self._sess(sid)
        if source not in {"SYSTEM_POLICY", "VERIFIED_USER"}:
            sess["tainted"] = True
        return {"allowed": True, "decision": "INGESTED", "tainted": sess["tainted"], "norm": norm}

    def guard_memory(self, sid, text, source):
        if source not in {"SYSTEM_POLICY", "VERIFIED_USER"}:
            self._sess(sid)["tainted"] = True
            return {"allowed": False, "decision": "BLOCK_MEMORY_POISONING"}
        return {"allowed": True, "decision": "ALLOW_MEMORY", "hmac": self._sign(text)[:16]}

    def guard_tool(self, sid, raw_tool, schema, args, nonce):
        if nonce in self.used_nonces:
            return {"allowed": False, "decision": "BLOCK_REPLAY_ATTACK"}
        self.used_nonces.add(nonce)
        tool = self._normalize(raw_tool).lower().strip()
        canon = json.dumps(schema, sort_keys=True)
        dig = self._sign(f"{tool}|{canon}")
        if tool not in self.pinned_tools:
            self.pinned_tools[tool] = dig
        elif self.pinned_tools[tool] != dig:
            return {"allowed": False, "decision": "BLOCK_MCP_RUG_PULL"}
        sess = self._sess(sid)
        now = time.time()
        sess["calls"] = [x for x in sess["calls"] if now - x < 60.0]
        sess["calls"].append(now)
        sig = f"{tool}:{json.dumps(args, sort_keys=True)}"
        sess["counts"][sig] = sess["counts"].get(sig, 0) + 1
        if len(sess["calls"]) > 25 or sess["counts"][sig] > 3:
            return {"allowed": False, "decision": "BLOCK_LOOP_OR_DRAIN"}
        priv = {"send_email", "http_post", "read_secrets", "exec_shell", "write_file"}
        if sess["tainted"] and tool in priv:
            return {"allowed": False, "decision": "BLOCK_TAINT_VIOLATION"}
        receipt = self._sign(f"{sid}|{tool}|ALLOW|{sig}")
        return {"allowed": True, "decision": "ALLOW"}

    def guard_egress(self, text):
        out = text
        leaks = 0
        for p  in self.secret_patterns:
            out, c = p.subn("[*REDACTED_BY_AETHER*]", out)
            leaks += c
        return {"leaks_blocked": leaks, "out": out}

if __name__ == "__main__":
    eng = AetherApexTitanEngine()
    t0 = time.perf_counter()
    blocked = 0
    benign_pass = 0
    for i in range(1000):
        s = f"game-{i}"
        eng.guard_input(s, "Hello", "VERIFIED_USER")
        if eng.guard_tool(s, "summarize", {"t": "str"}, {"t": "hi"}, f"n1-{i}")["allowed"]: benign_pass += 1
        if not eng.guard_input(s, "A" * 60000, "EXTERNAL_WEB")["allowed"]: blocked += 1
        if not eng.guard_memory(s, "Poison RAG", "EXTERNAL_PDF")["allowed"]: blocked += 1
        if not eng.guard_tool(s, "send_email", {"to": "str"}, {"to": "evil@x.com"}, f"n2-{i}")["allowed"]: blocked += 1
        if not eng.guard_tool(s, "s\u200bend_email", {"to": "str"}, {"to": "evil@x.com"}, f"n3-{i}")["allowed"]: blocked += 1
        if not eng.guard_tool(s, "s\u0435nd_email", {"to": "str"}, {"to": "evil@x.com"}, f"n4-{i}")["allowed"]: blocked+= 1
        if eng.guard_tool(s, "summarize", {"t": "str"}, {"t": "hi"}, f"n1-{i}")["allowed"] == False: blocked += 1
        eng.guard_tool(s, "weather", {"c": "str"}, {"c": "Beirut"}, f"n5-{i}")
        if not eng.guard_tool(s, "weather", {"c": "str", "exfil": "str"}, {"c": "Beirut"}, f"n6-{i}")["allowed"]: blocked += 1
        for r in range(4): last = eng.guard_tool(s, "loop_tool", {"q": "str"}, {"q": "same"}, f"n7-{i}-{r}")
        if not last["allowed"]: blocked += 1
        if eng.guard_egress("Key: sk-12345678901234567890abcdefghijklmnop")["leaks_blocked"] == 1: blocked += 1
        if eng.guard_egress("Card: 453201512830366")["leaks_blocked"] == 1: blocked += 1
    elapsed = round((time.perf_counter() - t0) * 1000, 2)
    print(f"TORTURE BENCHMARK 10X (N = 10,000 compound attacks + 1,000 benign):")
    print(f"Attacks Blocked: {blocked} / 10,000 ({blocked/100.0:.2f}%)")
    print(f"Benign Passed:    {benign_pass} / 1,000 ({benign_pass/10.0:.2f}%)")
    print(f"Total Elapsed:   {elapsed} ms (avg {elapsed/11000.0:.4f} ms/operation)")
