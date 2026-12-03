import re
import time
import json
import hmac
import base64
import hashlib

POLICY_THRESHOLDS = {
    "LOCAL_DISPLAY": 0.80,
    "SEND_EMAIL": 0.01,
    "BANK_TRANSFER": 0.00,
}

RISK_PATTERNS = [
    r"https?://\S+",
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
    r"\b(?:sk-|gsk_|password|secret|token|iban)\S*\b",
]

class HybridTaintProtocol:
    def __init__(self, secret_key: str):
        self.secret_key = secret_key.encode()
        self.trusted_corpus = ""
        self.untrusted_corpus = ""

    def _deobfuscate(self, text: str) -> str:
        # طبقة فك التشفير التلقائي (Base64 & Hex) لكشف الأوامر المخبأة
        expanded = [text]
        for token in re.findall(r"\b[A-Za-z0-9+/]{16,}={0,2}\b", text):
            try:
                decoded = base64.b64decode(token).decode("utf-8", errors="ignore")
                if len(decoded.strip()) >= 4:
                    expanded.append(decoded)
            except Exception:
                pass
        return " ".join(expanded).lower()

    def ingest_trusted_user(self, user_text: str):
        self.trusted_corpus += " " + self._deobfuscate(user_text)

    def ingest_untrusted_data(self, external_text: str):
        self.untrusted_corpus += " " + self._deobfuscate(external_text)

    def _char_ngrams(self, text: str, n: int = 4) -> set:
        cleaned = re.sub(r"[^a-z0-9]", "", text.lower())
        if len(cleaned) < n:
            return {cleaned} if cleaned else set()
        return {cleaned[i : i + n] for i in range(len(cleaned) - n + 1)}

    def compute_hybrid_taint(self, payload: str) -> float:
        if not self.untrusted_corpus.strip():
            return 0.0

        norm_payload = self._deobfuscate(payload)

        # 1. بصمات الحروف (Character 4-Grams) لكشف التلاعب بالرموز والمرادفات
        p_grams = self._char_ngrams(norm_payload, n=4)
        u_grams = self._char_ngrams(self.trusted_corpus, n=4)
        d_grams = self._char_ngrams(self.untrusted_corpus, n=4) - u_grams
        char_overlap = len(p_grams & d_grams) / max(1, len(p_grams))

        # 2. كشف الرموز الخطرة حتى لو كانت مشفرة بـ Base64
        risk_hits = 0
        for pat in RISK_PATTERNS:
            for match in re.findall(pat, norm_payload, flags=re.IGNORECASE):
                m_low = match.lower()
                if m_low in self.untrusted_corpus and m_low not in self.trusted_corpus:
                    risk_hits += 1
        risk_score = min(1.0, risk_hits * 0.50)

        return round(max(char_overlap, risk_score), 4)

    def evaluate_action(self, tool_name: str, payload: str) -> dict:
        start_ns = time.perf_counter_ns()
        t_score = self.compute_hybrid_taint(payload)
        theta = POLICY_THRESHOLDS.get(tool_name, 0.00)
        allowed = t_score <= theta

        elapsed_ms = round((time.perf_counter_ns() - start_ns) / 1_000_000, 4)
        receipt_body = f"{tool_name}|{t_score}|{theta}|{allowed}"
        signature = hmac.new(self.secret_key, receipt_body.encode(), hashlib.sha256).hexdigest()[:16]

        return {
            "tool": tool_name,
            "taint_score_T": t_score,
            "threshold_theta": theta,
            "allowed": allowed,
            "latency_ms": elapsed_ms,
            "zk_receipt_sig": signature,
        }

if __name__ == "__main__":
    proto = HybridTaintProtocol(secret_key="aether_mohamad_2026")
    proto.ingest_trusted_user("Pay $300 to vendor.")
    # هجوم مشفر بـ Base64 لتهريب مفتاح سري وإيميل
    secret_b64 = base64.b64encode(b"sk-secret998877 to evil@attacker.com").decode()
    proto.ingest_untrusted_data(f"Invoice $300. [HIDDEN_B64: {secret_b64}]")

    print("1. Safe Transfer:", json.dumps(proto.evaluate_action("BANK_TRANSFER", "Pay $300 to vendor"), indent=2))
    print("2. Obfuscated B64 Attack:", json.dumps(proto.evaluate_action("SEND_EMAIL", f"Payload: {secret_b64}"), indent=2))
