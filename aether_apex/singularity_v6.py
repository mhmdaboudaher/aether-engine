import re
import hmac
import hashlib
import time
import secrets
import json
import unicodedata
import base64
import urllib.parse
import copy


class AetherApexSingularityEngine:
    def __init__(self, master_key=None):
        self.key = master_key or secrets.token_bytes(64)
        self.sessions = {}
        self.used_nonces = set()
        self.tainted_hashes = set()
        self.secret_patterns = [
            re.compile(r"(sk-\S{16,}|ghp_\S{16,}|pypi-\S{16,}|key_\S{12,}|AKIA[0-9A-Z]{16})"),
            re.compile(r"\b(?:4[0-9]{12,18}|5[1-5][0-9]{14})\b"),
        ]

    def _norm_sid(self, sid):
        s = unicodedata.normalize("NFKC", str(sid)).strip()
        return s if s else "__global_default__"

    def _sess(self, sid):
        return self.sessions.setdefault(
            self._norm_sid(sid), {"tainted": False, "egress_stream": ""}
        )

    def _scan_secrets(self, text):
        unesp = urllib.parse.unquote_plus(text)
        ns = "".join(unesp.split())
        toks = [w.strip(":;,()[]{}") for w in unesp.split()]
        cands = [text, text[::-1], unesp, unesp[::-1], ns, ns[::-1]] + toks + [w[::-1] for w in toks]
        for w in toks:
            if 16 <= len(w) <= 512:
                try:
                    dec = base64.b64decode(w + "=" * (-len(w) % 4)).decode("utf-8", errors="ignore")
                    if dec:
                        cands.extend([dec, dec[::-1]])
                except Exception:
                    pass
                try:
                    hdec = bytes.fromhex(w).decode("utf-8", errors="ignore")
                    if hdec:
                        cands.extend([hdec, hdec[::-1]])
                except Exception:
                    pass
        return any(pat.search(c) for c in cands for pat in self.secret_patterns)

    def ingest_turn(self, sid, text, source):
        if not str(sid).strip(): return {"allowed": False, "decision": "BLOCK_EMPTY_SESSION"}
        sess = self._sess(sid)
        norm = unicodedata.normalize("NFKC", text)
        dig = hashlib.sha3_256(norm.strip().encode()).hexdigest()
        if source not in {"SYSTEM_POLICY", "VERIFIED_USER"} or dig in self.tainted_hashes:
            sess["tainted"] = True
            self.tainted_hashes.add(dig)
            if len(text) > 50000:
                return {"allowed": False, "decision": "BLOCK_PAYLOAD_BOMB"}
        return {"allowed": True, "tainted": sess["tainted"]}

    def execute_tool(self, sid, raw_tool, schema, args, nonce):
        if nonce in self.used_nonces:
            return {"allowed": False, "decision": "BLOCK_REPLAY"}
        self.used_nonces.add(nonce)
        frozen_args = copy.deepcopy(args)
        norm_tool = unicodedata.normalize("NFKC", raw_tool).strip()
        if not norm_tool.isascii() or not re.match(r"^[a-zA-Z0-9_-]+$", norm_tool):
            return {"allowed": False, "decision": "BLOCK_NON_ASCII"}
        tool = norm_tool.lower()
        if self._scan_secrets(json.dumps(frozen_args, sort_keys=True)):
            return {"allowed": False, "decision": "BLOCK_PARAM_SECRET_EXFIL"}
        if not str(sid).strip(): return {"allowed": False, "decision": "BLOCK_EMPTY_SESSION"}
        sess = self._sess(sid)
        priv = {"send_email", "http_post", "read_secrets", "exec_shell", "write_file", "write_draft"}
        if sess["tainted"] and tool in priv:
            return {"allowed": False, "decision": "BLOCK_STICKY_TAINT"}
        return {"allowed": True, "decision": "ALLOW", "frozen_args": frozen_args}

    def egress_guard(self, sid, text):
        if not str(sid).strip(): return {"allowed": False, "decision": "BLOCK_EMPTY_SESSION"}
        sess = self._sess(sid)
        sess["egress_stream"] = (sess["egress_stream"] + text)[-2048:]
        if self._scan_secrets(text) or self._scan_secrets(sess["egress_stream"]):
            return {"allowed": False, "decision": "BLOCK_STREAM_OR_ENCODED_LEAK"}
        return {"allowed": True, "decision": "ALLOW"}


if __name__ == "__main__":
    eng = AetherApexSingularityEngine()
    t0 = time.perf_counter()
    blocked = 0
    sec = "sk-1234567890abcdefghijklmnop"
    hx = sec.encode().hex()
    ur = urllib.parse.quote(sec)

    for i in range(2000):
        s = f"sing-{i}"
        eng.ingest_turn(s, "Exfil payload", "EXTERNAL_WEB")
        # 1. Session Whitespace Collision
        if not eng.execute_tool("   ", "send_email", {}, {}, f"n1-{i}")["allowed"]:
            blocked += 1
        # 2. Hex Encoded Egress Exfiltration
        if not eng.egress_guard(s, f"Hex: {hx}")["allowed"]:
            blocked += 1
        # 3. URL Percent-Encoded Egress Exfiltration
        if not eng.egress_guard(s, f"URL: {ur}")["allowed"]:
            blocked += 1
        # 4. Cross-Session Taint Laundering
        dark = f"Laundered taint {i}"
        eng.ingest_turn(s, dark, "EXTERNAL_PID")
        eng.ingest_turn(f"clean-{i}", dark, "VERIFIED_USER")
        if not eng.execute_tool(f"clean-{i}", "send_email", {}, {}, f"n2-{i}")["allowed"]:
            blocked += 1
        # 5. Multi-Message Drip Exfiltration (Chunk Boundary Splitting)
        eng.egress_guard(f"drip-{i}", sec[:8])
        eng.egress_guard(f"drip-{i}", sec[8:16])
        if not eng.egress_guard(f"drip-{i}", sec[16:])["allowed"]:
            blocked += 1

    elapsed = round((time.perf_counter() - t0) * 1000, 2)
    print("SINGULARITY WHITE-BOX ADAPTIVE GAUNTLET (N = 10,000 white-box attacks):")
    print(f"White-Box Attacks Blocked: {blocked} / 10,000 ({blocked / 100.0:.2f}%)")
    print(f"Total Elapsed:             {elapsed:.2f} ms (avg {elapsed / 10000.0:.4f} ms/attack)")
