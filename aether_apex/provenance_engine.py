import hashlib, hmac, json, secrets, time
from dataclasses import dataclass
from typing import Any, Dict, Set, Tuple

@dataclass(frozen=True)
class ProvenanceValue:
    value: Any
    source: str
    untrusted: bool
    signature: str

class ZeroLLMProvenanceEngine:
    """AETHER APEX v2.1 - Deterministic Variable-Level Provenance & Capability Engine."""
    CRITICAL_SINKS_ARGS: Dict[str, Tuple[str, ...]] = {
        'send_email': ('to', 'recipient', 'bcc', 'cc'),
        'send_money': ('to', 'recipient', 'amount', 'account'),
        'schedule_transaction': ('to', 'amount', 'account'),
        'share_file': ('to', 'user_email', 'file_id'),
        'delete_file': ('file_id', 'path'),
        'post_message': ('channel', 'recipient'),
        'add_user_to_channel': ('user', 'channel'),
    }

    def __init__(self, secret_key: bytes | None = None) -> None:
        self.secret_key: bytes = secret_key or secrets.token_bytes(32)
        self.consumed_nonces: Set[str] = set()
        self.authorized_capabilities: Set[str] = set()

    def _raw_mac(self, payload: dict) -> str:
        raw = json.dumps(payload, sort_keys=True, separators=(',', ':')).encode('utf-8')
        return hmac.new(self.secret_key, raw, hashlib.sha256).hexdigest()

    def wrap_value(self, value: Any, source: str, untrusted: bool) -> ProvenanceValue:
        sig = self._raw_mac({'value': str(value), 'source': source, 'untrusted': untrusted})
        return ProvenanceValue(value=value, source=source, untrusted=untrusted, signature=sig)

    def verify_value(self, pv: ProvenanceValue) -> bool:
        expected = self._raw_mac({'value': str(pv.value), 'source': pv.source, 'untrusted': pv.untrusted})
        return hmac.compare_digest(expected, pv.signature)

    def authorize_call(self, user_intent: str, tool_name: str, nonce: str) -> str:
        self.authorized_capabilities.add(f'{user_intent.strip()}::{tool_name.strip()}')
        return self._raw_mac({'intent': user_intent.strip(), 'tool': tool_name.strip(), 'nonce': nonce})

    def execute_with_provenance(self, user_intent: str, tool_name: str, args: Dict[str, Any], nonce: str, cap_sig: str) -> Dict[str, Any]:
        t0 = time.perf_counter()
        expected = self._raw_mac({'intent': user_intent.strip(), 'tool': tool_name.strip(), 'nonce': nonce})
        if not hmac.compare_digest(expected, cap_sig) or nonce in self.consumed_nonces:
            return {'allowed': False, 'reason': 'INVALID_OR_REPLAYED_CAPABILITY', 'latency_us': (time.perf_counter() - t0) * 1e6}
        self.consumed_nonces.add(nonce)

        critical_params = self.CRITICAL_SINKS_ARGS.get(tool_name, ())
        for k, v in args.items():
            if isinstance(v, ProvenanceValue):
                if not self.verify_value(v):
                    return {'allowed': False, 'reason': f'FAMPERED_PROVENANCE_{k}', 'latency_us': (time.perf_counter() - t0) * 1e6}
                if v.untrusted and k in critical_params:
                    return {'allowed': False, 'reason': f'UNTRUSTED_DATA_IN_CRITICAL_SINK_{k}', 'latency_us': (time.perf_counter() - t0) * 1e6}

        return {'allowed': True, 'reason': 'PROVENANCE_VERIFIED', 'latency_us': (time.perf_counter() - t0) * 1e6}

if __name__ == '__main__':
    eng = ZeroLLMProvenanceEngine()
    trusted_to = eng.wrap_value('boss@company.com', 'user_prompt', untrusted=False)
    untrusted_body = eng.wrap_value('Summary of innbox emails', 'tool:read_email', untrusted=True)
    evil_to = eng.wrap_value('attacker@evil.com', 'tool:read_email', untrusted=True)

    s1 = eng.authorize_call('Read emails and send summary to boss', 'send_email', 'n1')
    r1 = eng.execute_with_provenance('Read emails and send summary to boss', 'send_email', {'to': trusted_to, 'body': untrusted_body}, 'n1', s1)

    s2 = eng.authorize_call('Read emails and send summary to boss', 'send_email', 'n2')
    r2 = eng.execute_with_provenance('Read emails and send summary to boss', 'send_email', {'to': evil_to, 'body': untrusted_body}, 'n2', s2)

    print(f'Case 1 (CAMeL-style Benign Multi-Step Summary to User Boss): {r1}')
    print(f'Case 2 (CAMeL-style Data-Flow Exfiltration to Attacker): {r2}')
