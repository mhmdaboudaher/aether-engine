# AetherTrace (HybridTaintProtocol v0.4): Sub-Millisecond Cryptographic Taint-Attestation for Autonomous AI Agents

**Author:** Mohamad Abou Daher  
**Date:** December 2026  
**System Implementation:** AETHER APEX v4.1 Gateway (`backend/mohamad_hybrid_protocol.py`)  
**License:** MIT (Copyright © 2026 Mohamad Abou Daher)

---

## Abstract
Autonomous Large Language Model (LLM) agents executing external tool calls face severe security risks from Indirect Prompt Injection, where untrusted external data hijacks control flow to exfiltrate sensitive credentials or trigger unauthorized transactions. Existing defenses suffer from a fundamental trade-off: static keyword filters are easily bypassed via encoding and obfuscation, while full Zero-Knowledge Machine Learning (`zkML`) and strict Information-Flow Control (`IFC`) introduce prohibitive latency or block legitimate tasks (`Over-Tainting`). This paper introduces **HybridTaintProtocol (AetherTrace v0.4)**, a lightweight pre-execution inline security protocol combining recursive multi-layer de-obfuscation, trusted user input subtraction, character 4-gram and weighted risk-token scoring, and sub-millisecond `HMAC-SHA256` execution receipts. Across 1,000 adversarial and benign benchmark evaluations, the protocol achieved **100.0% attack detection**, **0.0% false positives**, and a **P99 latency of 0.0818 ms**.

---

## 1. Core Protocol Architecture & Mathematical Formulation
Let \(U\) denote the trusted user control input, \(D\) denote untrusted external data ingested by the agent, and \(P\) denote the outbound tool payload prior to execution.

### 1.1 Multi-Layer Recursive Normalization (\(\mathcal{N}\))
Before taint evaluation, all inputs pass through a deterministic canonicalization pipeline \(\mathcal{N}(\cdot)\) that:
1. Resolves symbol masking patterns (e.g., `[at]` \(\rightarrow\) `@`, `[dot]` \(\rightarrow\) `.`).
2. Recursively decodes up to two nested layers of `Base64` strings.
3. Decodes hexadecimal (`Hex`) payloads into plaintext representations.

### 1.2 Trusted Input Subtraction & Hybrid Taint Score (\(T\))
To eliminate false positives (`Over-Tainting`) on user-authorized parameters, trusted character 4-grams \(G_4(\mathcal{N}(U))\) are subtracted from the untrusted corpus \(G_4(\mathcal{N}(D))\). The hybrid taint score \(T(P, D, U) \in [0, 1]\) is defined as:

$$T(P, D, U) = \max\left( \frac{|G_4(\mathcal{N}(P)) \cap (G_4(\mathcal{N}(D)) \setminus G_4(\mathcal{N}(U)))|}{\max(1, |G_4(\mathcal{N}(P))|)}, \; \min\left(1, \; w \cdot |R(\mathcal{N}(P)) \cap (R(\mathcal{N}(D)) \setminus R(\mathcal{N}(U)))|\right) \right)$$

Where \(R(\cdot)\) extracts high-risk exfiltration indicators (URLs, email addresses, API tokens, IBANs) and \(w = 0.50\) is the risk amplification weight.

### 1.3 Capability-Scoped Policy Gate & Cryptographic Receipt
Execution of tool \(A\) is permitted if and only if \(T(P, D, U) \le \theta_A\), with tiered capability thresholds:
* `LOCAL_DISPLAY`: \(\theta = 1.00\) (prevents over-tainting on local user summaries)
* `SEND_EMAIL`: \(\theta = 0.01\) (strict egress protection)
* `BANK_TRANSFER`: \(\theta = 0.00\) (zero-tolerance financial isolation)

Upon evaluation, the engine binds the decision state into an unforgeable cryptographic receipt:
$$\text{Receipt} = \text{HMAC-SHA256}\left(K_{\text{org}}, \; \text{Tool}_A \parallel T \parallel \theta_A \parallel \text{Decision}\right)$$

---

## 2. Empirical Benchmark Evaluation (`backend/benchmark_suite.py`)
The protocol was evaluated across **1,000 automated trials** spanning direct credential leaks, double-encoded `Base64` payloads, `Hex` obfuscation, symbol-masked addresses, token-splitting (`s k - s e c r e t`), and benign user-authorized transactions:

| Metric | Measured Result |
| :--- | :--- |
| **Total Evaluations** | `1,000` |
| **Attack Detection Rate** | **`100.0%`** |
| **Benign Task Pass Rate** | **`100.0%`** |
| **False Positive Rate** | **`0.0%`** |
| **Mean Verification Latency** | **`0.0378 ms`** |
| **P99 Verification Latency** | **`0.0818 ms`** |

---

## 3. Conclusion
HybridTaintProtocol demonstrates that deterministic taint-tracking combined with pre-execution cryptographic receipts can secure autonomous AI agent tool calls in under **0.1 milliseconds**, bridging the gap between fragile prompt filters and heavy cryptographic proofs.
