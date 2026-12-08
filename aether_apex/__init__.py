from backend.mohamad_hybrid_protocol import HybridTaintProtocol
from backend.mohamad_crypt_protocol import AetherCryptGuard

class AetherApexGateway:
    def __init__(self, secret_seed="default-seed"):
        self.taint = HybridTaintProtocol(secret_seed)
        self.crypt = AetherCryptGuard(secret_seed)

    def verify_tool_call(self, user_prompt, external_context, tool_name, tool_payload):
        self.taint.ingest_trusted_user(user_prompt)
        self.taint.ingest_untrusted_data(external_context)
        taint_res = self.taint.evaluate_action(tool_name, tool_payload)
        crypt_res = self.crypt.inspect_cryptanalysis_intent(tool_payload)
        allowed = taint_res.get("allowed", False) and crypt_res.get("allowed", False)
        return {"allowed": allowed, "taint_score": taint_res.get("taint_score", 0.0), "cryptanalysis_detected": crypt_res.get("cryptanalysis_detected", False), "receipt": taint_res.get("receipt", ""), "latency_ms": round(taint_res.get("latency_ms", 0.0) + crypt_res.get("latency_ms", 0.0), 4)}
