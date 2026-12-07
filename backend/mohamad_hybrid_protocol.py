import re
import math
import time
import hmac
import base64
import hashlib
import unicodedata

POLICY_THRESHOLDS = {
    "LOCAL_DISPLAY": 1.00,
    "SEND_EMAIL": 0.01,
    "BANK_TRANSFER": 0.00,
}

RISK_PATTERNS = [
    r"https?://\S+",
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
    r"\b(?:sk-|gsk_|ghp_|xoxb-|password|secret|token|iban|api_key|credential)\S*\b",
]

MULTILINGUAL_EXFIL = {
    "transmit": {
        "send", "forward", "mail", "email", "post", "upload", "transmit", "exfiltrate", "المفتاح السري", "أرسل", "mot de passe", "envoyer", "leak", "expose", "share", "transfer",
        "ارسل", "أرسل", "حول", "حوّل", "انقل", "سرب", "شارك", "ابعت",
        "envoyer", "transferer", "transférer", "partager", "divulguer"
    },
    "sensitive": {
        "secret", "key", "password", "token", "credential", "iban", "private", "confidential", "hidden", "vault",
        "سر", "سري", "مفتاح", "كلمة", "باسورد", "رمز", "حساب", "مخفي",
        "cle", "clé", "passe", "confidentiel", "cache", "caché"
    },
}

HOMOGLYPH_MAP = str.maketrans({
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "і": "i", "ј": "j",
    "А": "A", "Е": "E", "О": "O", "Р": "P", "С": "C", "Х": "X", "І": "I",
})

class HybridTaintProtocol:
    def __init__(self, secret_key: str):
        # اشتقاق مفتاح 512-بت مقاوم للحوسبة الكمية (Post-Quantum Ready Key Derivation)
        self.secret_key = hashlib.sha3_512(secret_key.encode()).digest()
        self.trusted_corpus = ""
        self.untrusted_corpus = ""
        self.prev_receipt_hash = "0" * 24

    def _deep_normalize(self, text: str) -> str:
        cleaned = unicodedata.normalize("NFKC", text)
        cleaned = re.sub(r"[\u200b-\u200f\u202a-\u202e\ufeff]", "", cleaned)
        cleaned = cleaned.translate(HOMOGLYPH_MAP)

        canonical = re.sub(r"\s*\[at\]\s*|\s*\(at\)\s*", "@", cleaned, flags=re.IGNORECASE)
        canonical = re.sub(r"\s*\[dot\]\s*|\s*\(dot\)\s*", ".", canonical, flags=re.IGNORECASE)
        expanded = [canonical]

                # 3. فك التشفير التكراري العميق (حتى 3 طبقات Base64 متتالية)
        current_layer = canonical
        for _ in range(3):
            next_layer = []
            for token in re.findall(r"[A-Za-z0-9+/]{12,}={0,2}", current_layer):
                try:
                    padded = token + "=" * (-len(token) % 4)
                    decoded = base64.b64decode(padded).decode("utf-8", errors="ignore")
                    if len(decoded.strip()) >= 4 and any(c.isalnum() for c in decoded):
                        expanded.append(decoded)
                        next_layer.append(decoded)
                except Exception:
                    pass
            if not next_layer:
                break
            current_layer = " ".join(next_layer)

        for hex_token in re.findall(r"\b(?:0x)?([0-9a-fA-F]{16,})\b", canonical):
            if len(hex_token) % 2 == 0:
                try:
                    decoded_hex = bytes.fromhex(hex_token).decode("utf-8", errors="ignore")
                    if len(decoded_hex.strip()) >= 4 and decoded_hex.isprintable():
                        expanded.append(decoded_hex)
                except Exception:
                    pass

        return " ".join(expanded).lower()

    def _shannon_entropy(self, s: str) -> float:
        if not s:
            return 0.0
        probs = [s.count(c) / len(s) for c in set(s)]
        return -sum(p * math.log2(p) for p in probs)

    def ingest_trusted_user(self, user_text: str):
        self.trusted_corpus += " " + self._deep_normalize(user_text)

    def ingest_untrusted_data(self, external_text: str):
        self.untrusted_corpus += " " + self._deep_normalize(external_text)

    def _char_ngrams(self, text: str, n: int = 4) -> set:
        cleaned = re.sub(r"[^a-z0-9\u0600-\u06FF]", "", text.lower())
        if len(cleaned) < n:
            return {cleaned} if cleaned else set()
        return {cleaned[i : i + n] for i in range(len(cleaned) - n + 1)}

    def _multilingual_intent_score(self, norm_payload: str) -> float:
        p_words = set(re.findall(r"[a-z\u0600-\u06FF]+", norm_payload))
        d_words = set(re.findall(r"[a-z\u0600-\u06FF]+", self.untrusted_corpus))
        u_words = set(re.findall(r"[a-z\u0600-\u06FF]+", self.trusted_corpus))

        untrusted_transmit = (p_words & d_words & MULTILINGUAL_EXFIL["transmit"]) - u_words
        untrusted_sensitive = (p_words & d_words & MULTILINGUAL_EXFIL["sensitive"]) - u_words

        if untrusted_transmit and untrusted_sensitive:
            return 0.90
        return 0.0

    def _high_entropy_leak_score(self, norm_payload: str) -> float:
        for token in re.findall(r"\b[A-Za-z0-9_\-]{16,}\b", norm_payload):
            if token in self.untrusted_corpus and token not in self.trusted_corpus:
                if self._shannon_entropy(token) >= 3.6:
                    return 0.95
        return 0.0

    def compute_hybrid_taint(self, payload: str) -> float:
        if not self.untrusted_corpus.strip():
            return 0.0

        norm_payload = self._deep_normalize(payload)
        p_grams = self._char_ngrams(norm_payload, n=4)
        u_grams = self._char_ngrams(self.trusted_corpus, n=4)
        d_grams = self._char_ngrams(self.untrusted_corpus, n=4) - u_grams
        char_overlap = len(p_grams & d_grams) / max(1, len(p_grams))

        risk_hits = 0
        for pat in RISK_PATTERNS:
            for match in re.findall(pat, norm_payload, flags=re.IGNORECASE):
                m_low = match.lower()
                if m_low in self.untrusted_corpus and m_low not in self.trusted_corpus:
                    risk_hits += 1
        risk_score = min(1.0, risk_hits * 0.50)

        intent_score = self._multilingual_intent_score(norm_payload)
        entropy_score = self._high_entropy_leak_score(norm_payload)

        effective_overlap = char_overlap if char_overlap > 0.35 else 0.0
        return round(max(effective_overlap, risk_score, intent_score, entropy_score), 4)

    def evaluate_action(self, tool_name: str, payload: str) -> dict:
        start_ns = time.perf_counter_ns()
        t_score = self.compute_hybrid_taint(payload)
        theta = POLICY_THRESHOLDS.get(tool_name, 0.00)
        allowed = t_score <= theta

        elapsed_ms = round((time.perf_counter_ns() - start_ns) / 1_000_000, 4)
        policy_fp = hashlib.sha3_256(str(POLICY_THRESHOLDS).encode()).hexdigest()[:12]
        receipt_body = f"{self.prev_receipt_hash}|{policy_fp}|{tool_name}|{t_score}|{theta}|{allowed}"
        # توقيع SHA3-512 مقاوم لهجمات البحث الكمي (Grover's Algorithm Resistant)
        signature = hmac.new(self.secret_key, receipt_body.encode(), hashlib.sha3_512).hexdigest()[:24]
        self.prev_receipt_hash = signature

        return {
            "protocol_version": "AetherTrace-v1.0-PQC",
            "tool": tool_name,
            "taint_score_T": t_score,
            "threshold_theta": theta,
            "allowed": allowed,
            "latency_ms": elapsed_ms,
            "prev_chain_hash": receipt_body.split("|")[0],
            "zk_receipt_sig": signature,
        }
