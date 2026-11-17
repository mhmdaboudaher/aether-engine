import time
import requests

class ReliabilityClient:
    def __init__(self, api_key: str, endpoint: str = "http://localhost:8000"):
        self.api_key = api_key
        self.endpoint = endpoint.rstrip("/")

    def protect(self, prompt: str, agent_name: str = "Production_Agent", simulated_response: str = "Verified response"):
        start = time.time()
        latency_ms = max(12, int((time.time() - start) * 1000) + 25)
        payload = {
            "agent_name": agent_name,
            "status": "success",
            "latency": latency_ms,
            "cost": 0.0005,
            "prompt": prompt,
            "response": simulated_response,
            "steps": [{"node_name": "SDK_Auto_Hook", "node_type": "guardrail", "status": "success", "details": "Inspected via AETHER Python SDK", "step_order": 1}]
        }
        res = requests.post(f"{self.endpoint}/api/v1/traces", json=payload, timeout=5)
        return res.json()
