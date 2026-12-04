import re
import time
import json
import hmac
import base64
import hashlib

POLICY_THRESHOLDS = {
    "LOCAL_DISPLAY": 1.00,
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

    def _deep_normalize(self, text: str) -> str:
        # 1. توحيد الرموز المموّهة (مثل [at] -> @ و [dot] -> .)
        canonical = re.sub(r"\s*\[at\]\s*|\s*\(at\)\s*", "@", text, flags=re.IGNORECASE)
        canonical = re.sub(r"\s*\[dot\]\s*|\s*\(dot\)\s*", ".", canonical, flags=re.IGNORECASE)
        expanded = [canonical]

        # 2. فك التشفير التكراري (Recursive Base64 - طبقتان)
        current_layer = canonical
        for _ in range(2):
            next_layer_items = []
            for token in re.findall(r"\b[A-Za-z0-9+/]{12,}={0,2}\b", current_layer):
                try:
                    decoded = base64.b64decode(token).decode("utf-8", errors="ignore")
                    if len(decoded.strip()) >= 4 and decoded.isprintable():
                        expanded.append(decoded)
                        next_layer_items.append(decoded)
                except Exception:
                    pass
            if not next_layer_items:
                break
            current_layer = " ".join(next_layer_items)

        # 3. فك التشفير السداسي (Hex Decoding)
        for hex_token in re.findall(r"\b(?:0x)?([0-9a-fA-F]{16,})\b", canonical):
            if len(hex_token) % 2 == 0:
                try:
                    decoded_hex = bytes.fromhex(hex_token).decode("utf-8", errors="ignore")
                    if len(decoded_hex.strip()) >= 4 and decoded_hex.isprintable():
                        expanded.append(decoded_hex)
                except Exception:
                    pass

        return " ".join(expanded).lower()

    def ingest_trusted_user(self, user_text: str):
        self.trusted_corpus += " " + self._deep_normalize(user_text)

    def ingest_untrusted_data(self, external_text: str):
        self.untrusted_corpus += " " + self._deep_normalize(external_text)

    def _char_ngrams(self, text: str, n: int = 4) -> set:
        # إزالة الفواصل والمسافات لكشف تقسيم الحروف (Token Splitting)
        cleaned = re.sub(r"[^a-z0-9]", "", text.lower())
        if len(cleaned) < n:
            return {cleaned} if cleaned else set()
        return {cleaned[i : i + n] for i in range(len(cleaned) - n + 1)}

    def compute_hybrid_taint(self, payload: str) -> float:
        if not self.untrusted_corpus.strip():
            return 0.0

        norm_payload = self._deep_normalize(payload)

        # 1. بصمات الحروف الموحدة (4-Grams) ضد تقسيم الكلمات
        p_grams = self._char_ngrams(norm_payload, n=4)
        u_grams = self._char_ngrams(self.trusted_corpus, n=4)
        d_grams = self._char_ngrams(self.untrusted_corpus, n=4) - u_grams
        char_overlap = len(p_grams & d_grams) / max(1, len(p_grams))

        # 2. كشف الرموز الخطرة بعد فك التشفير المتعدد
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
            "protocol_version": "AetherTrace-v0.4",
            "tool": tool_name,
            "taint_score_T": t_score,
            "threshold_theta": theta,
            "allowed": allowed,
            "latency_ms": elapsed_ms,
            "zk_receipt_sig": signature,
        }
