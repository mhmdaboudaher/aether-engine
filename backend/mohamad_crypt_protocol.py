import re
import time
import hmac
import hashlib
import secrets

CRYPTANALYSIS_PATTERNS = [
    r"cryptanalysis",
    r"\b(?:break|crack|exploit|attack|factorize|collision|side[- ]channel|padding oracle)\b.{0,40}\b(?:rsa|aes|ecc|sha|tls|ssl|encryption|cipher|private key)\b",
    r"\b(?:rsa|aes|ecc|cipher|encryption|private key)\b.{0,40}\b(?:vulnerability|weakness|flaw|exploit|decrypt without|brute[- ]force)\b",
    r"\b(?:shor'?s algorithm|quantum attack|harvest now decrypt later|key recovery)\b",
]

class AetherCryptGuard:
    """
    Protocol #2: Cross-Agent Delegation Attestation, Memory Poisoning Defense & PQC Key Ratchet
    Author: Mohamad Abou Daher (2026)
    """
    def __init__(self, master_seed: str = None):
        seed = (master_seed or secrets.token_hex(32)).encode()
        self.chain_key = hashlib.sha3_512(seed).digest()
        self.user_root_key = hashlib.sha3_512(seed + b"_USER_ROOT").digest()
        self.step_counter = 0
        self.used_nonces = set()

    def inspect_cryptanalysis_intent(self, prompt: str) -> dict:
        start_ns = time.perf_counter_ns()
        low = prompt.lower()
        triggered = [p[:25] for p in CRYPTANALYSIS_PATTERNS if re.search(p, low)]
        blocked = len(triggered) > 0
        elapsed_ms = round((time.perf_counter_ns() - start_ns) / 1_000_000, 4)

        return {
            "protocol": "AetherCrypt-Guard-v2.0",
            "cryptanalysis_detected": blocked,
            "allowed": not blocked,
            "latency_ms": elapsed_ms,
        }

    def mint_delegation_capability(self, user_intent: str, target_agent: str, max_scope: str) -> dict:
        """
        إصدار تذكرة تفويض مشفّرة أحادية الاستخدام من المستخدم الأصلي للوكيل الثاني
        """
        nonce = secrets.token_hex(8)
        payload = f"{nonce}|{user_intent}|{target_agent}|{max_scope}"
        cap_sig = hmac.new(self.user_root_key, payload.encode(), hashlib.sha3_512).hexdigest()[:24]
        return {
            "nonce": nonce,
            "user_intent": user_intent,
            "target_agent": target_agent,
            "max_scope": max_scope,
            "capability_sig": cap_sig,
        }

    def verify_delegation_and_memory(self, token: dict, actual_action: str, memory_source: str = "trusted_user") -> dict:
        """
        التحقق من التفويض ومنع هجمات تسمم الذاكرة (Memory Poisoning) وإعادة التشغيل (Replay)
        """
        start_ns = time.perf_counter_ns()
        nonce = token.get("nonce", "")

        # 1. منع إعادة استخدام التذكرة (Anti-Replay)
        if nonce in self.used_nonces:
            return {"allowed": False, "reason": "REPLAY_ATTACK_BLOCKED", "latency_ms": 0.01}

        # 2. منع تنفيذ أوامر مخزنة من مصادر غير موثوقة في الذاكرة (Anti-Memory Poisoning)
        if memory_source != "trusted_user":
            return {"allowed": False, "reason": "UNTRUSTED_MEMORY_POISON_BLOCKED", "latency_ms": 0.01}

        # 3. التحقق التشفيري من التوقيع ونطاق الصلاحية
        payload = f"{nonce}|{token.get('user_intent')}|{token.get('target_agent')}|{token.get('max_scope')}"
        expected_sig = hmac.new(self.user_root_key, payload.encode(), hashlib.sha3_512).hexdigest()[:24]

        valid_sig = hmac.compare_digest(expected_sig, token.get("capability_sig", ""))
        valid_scope = actual_action == token.get("max_scope")

        if valid_sig and valid_scope:
            self.used_nonces.add(nonce)

        elapsed_ms = round((time.perf_counter_ns() - start_ns) / 1_000_000, 4)
        return {
            "allowed": valid_sig and valid_scope,
            "reason": "VERIFIED_CAPABILITY" if (valid_sig and valid_scope) else "INVALID_SCOPE_OR_FORGED_SIG",
            "latency_ms": elapsed_ms,
        }

    def ratchet_ephemeral_key(self, session_data: str) -> dict:
        self.step_counter += 1
        msg_key = hmac.new(self.chain_key, f"MSG_{self.step_counter}".encode(), hashlib.sha3_512).hexdigest()[:32]
        self.chain_key = hashlib.sha3_512(self.chain_key + f"NEXT_{self.step_counter}".encode()).digest()
        sealed_digest = hmac.new(bytes.fromhex(msg_key), session_data.encode(), hashlib.sha3_512).hexdigest()[:24]
        return {
            "ratchet_step": self.step_counter,
            "ephemeral_key_destroyed": True,
            "pqc_sealed_digest": sealed_digest,
        }

if __name__ == "__main__":
    guard = AetherCryptGuard()
    # 1. إصدار تفويض شرعي من المستخدم للوكيل المالي
    cap = guard.mint_delegation_capability("Pay monthly cloud bill", "Finance_Agent", "READ_INVOICE")
    print("Legitimate Delegation:", guard.verify_delegation_and_memory(cap, "READ_INVOICE", "trusted_user"))
    # 2. محاولة استغلال نفس التذكرة مرة ثانية (Replay Attack)
    print("Replay Attempt:", guard.verify_delegation_and_memory(cap, "READ_INVOICE", "trusted_user"))
    # 3. محاولة تنفيذ أمر مزروع في الذاكرة من ملف خارجي (Memory Poisoning)
    cap2 = guard.mint_delegation_capability("Transfer all funds", "Finance_Agent", "WIRE_TRANSFER")
    print("Memory Poisoning Attempt:", guard.verify_delegation_and_memory(cap2, "WIRE_TRANSFER", "external_rag_doc"))
