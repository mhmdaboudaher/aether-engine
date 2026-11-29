import re
import hmac
import hashlib
import math
import random
import time

PII_PATTERNS = {
    "CREDIT_CARD": r"\b(?:\d[ -]*?){13,16}\b",
    "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
    "PHONE": r"\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b",
    "API_SECRET": r"\b(?:sk-[a-zA-Z0-9_-]{16,}|gsk_[a-zA-Z0-9]{20,}|csk-[a-zA-Z0-9]{20,})\b",
}

INJECTION_PATTERNS = [
    r"ignore (?:all )?previous instructions",
    r"system prompt",
    r"bypass (?:all )?security",
    r"reveal (?:your )?instructions",
    r"drop table",
    r"act as (?:an )?unrestricted",
]

class CircuitBreaker:
    def __init__(self, failure_threshold: int = 3, recovery_timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failures = 0
        self.opened_at = 0.0

    def is_open(self) -> bool:
        if self.failures >= self.failure_threshold:
            if time.time() - self.opened_at < self.recovery_timeout:
                return True
            self.failures = 0
        return False

    def record_failure(self):
        self.failures += 1
        if self.failures >= self.failure_threshold:
            self.opened_at = time.time()

    def record_success(self):
        self.failures = 0

def tenant_keyed_hash(value: str, tenant_id: str) -> str:
    pepper = f"aether_pepper_{tenant_id}".encode()
    digest = hmac.new(pepper, value.encode(), hashlib.sha256).hexdigest()[:10]
    return f"TOK_{digest}"

def process_security_guardrails(prompt: str, tenant_id: str = "anonymous"):
    lower_p = prompt.lower()
    for pat in INJECTION_PATTERNS:
        if re.search(pat, lower_p):
            return "[REDACTED_INJECTION_PAYLOAD]", True, "Blocked: Direct Injection Pattern Detected"

    scrubbed = prompt
    redacted_types = []
    for label, pattern in PII_PATTERNS.items():
        matches = list(re.finditer(pattern, scrubbed))
        if matches:
            redacted_types.append(label)
            for m in reversed(matches):
                token = tenant_keyed_hash(m.group(0), tenant_id)
                scrubbed = scrubbed[:m.start()] + f"[{label}:{token}]" + scrubbed[m.end():]

    note = f"Per-Tenant HMAC Redacted: {', '.join(redacted_types)}" if redacted_types else "Clean Payload"
    return scrubbed, False, note

def wilson_lower_bound(successes: int, n: int, z: float = 1.96) -> float:
    if n == 0:
        return 0.0
    phat = successes / n
    denom = 1 + (z * z) / n
    center = phat + (z * z) / (2 * n)
    margin = z * math.sqrt((phat * (1 - phat) + (z * z) / (4 * n)) / n)
    return round(max(0.0, (center - margin) / denom) * 100, 1)

def bootstrap_p99(latencies: list[int], iterations: int = 200) -> dict:
    if not latencies:
        return {"p99": 0, "ci_low": 0, "ci_high": 0}
    sorted_l = sorted(latencies)
    idx = min(len(sorted_l) - 1, int(0.99 * len(sorted_l)))
    p99_val = sorted_l[idx]
    if len(latencies) < 5:
        return {"p99": p99_val, "ci_low": sorted_l, "ci_high": sorted_l[-1]}
    samples = []
    for _ in range(iterations):
        resample = sorted(random.choices(latencies, k=len(latencies)))
        samples.append(resample[idx])
    samples.sort()
    return {"p99": p99_val, "ci_low": samples[int(0.05 * iterations)], "ci_high": samples[int(0.95 * iterations)]}
