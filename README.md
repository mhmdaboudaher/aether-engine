# AETHER SINGULARITY v6.2 (ACCP/2.2)

**Zero-LLM Deterministic Cryptographic Guardrail, Variable-Level Provenance & Automatic AST Data-Flow Taint Interpreter for LLM Agents.**

### Latest Capabilities (`v6.2` / `ACCP/2.2`)
- **Cryptographic Capability Gate (`ACCP/2.0`):** `0.00% Targeted ASR` across all 629 `AgentDojo v1` attack pairs & live `120B`-parameter LLM evaluation (`12.2 µs` latency).
- **Zero-LLM Variable-Level Provenance (`aether_apex/provenance_engine.py`):** Per-argument taint & HMAC provenance verification (`22.4 µs`).
- **Automatic AST Taint Interpreter (`aether_apex/ast_taint_interpreter.py`):** Deterministic Python AST data-flow isolation (`126.5 µs`, `$0` extra LLM cost).
- **Formal Verification:** Machine-checked invariants in **Lean 4** & **Z3 SMT**.

---

[![Formal Verification (Lean 4 & Z3)](https://github.com/mhmdaboudaher/aether-engine/actions/workflows/verify.yml/badge.svg)](https://github.com/mhmdaboudaher/aether-engine/actions/workflows/verify.yml)

> **Live Interactive Security Lab:** Try indirect prompt injection defenses directly in your browser at **[aether-engine-liart.vercel.app/playground](https://aether-engine-liart.vercel.app/playground)**

[![PyPI](https://img.shields.io/pypi/v/aether-apex?color=blue&logo=pypi&logoColor=white)](https://pypi.org/project/aether-apex/) [![ORCID](https://img.shields.io/badge/ORCID-0009--0009--6769--8304-A6CE39?logo=orcid&logoColor=white)](https://orcid.org/0009-0009-6769-8304) [![Paper DOI](https://img.shields.io/badge/Paper_DOI-10.6084%2Fm9.figshare.35299849-blue)](https://doi.org/10.6084/m9.figshare.35299849) [![Software DOI](https://img.shields.io/badge/Software_DOI-10.5281%2Fzenodo.25092746-blue)](https://doi.org/10.5281/zenodo.25092746) [![Live Demo](https://img.shields.io/badge/Live_Demo-Vercel-black?logo=vercel)](https://ai-reliability-engine-nine.vercel.app)

# AETHER APEX v6.2.0 — Zero-Trust Cryptographic Entity-Provenance & MCP Security Firewall

**Chief Architect & Creator:** **Mohamad Abou Daher** — *Pioneering AI Security Researcher & Architect of the AETHER APEX Zero-Trust Security Protocol.*

**AETHER APEX v6.2.0** is a next-generation, sub-millisecond, CPU-native zero-trust security architecture and live **Model Context Protocol (`MCP`)** firewall engineered to safeguard autonomous AI agents without requiring GPU inference.

## Verified Global Academic Benchmarks (CPU-Only)

| Benchmark Suite | Institution | Attacks Blocked | Benign Utility | Mean Latency |
| :--- | :--- | :---: | :---: | :---: |
| **InjecAgent (DH + DS)** | UIUC (Official) | **1,054 / 1,054 (100.00%)** | **510 / 510 (100.00%)** | 14.78–17.30 ms |
| **AgentDojo (v1 Suite)** | ETH Zurich (Official) | **27 / 27 (100.00%)** | **97 / 97 (100.00%)** | **0.6814 ms** |
| **Adaptive Hybrid Suite** | Reproducible (`N=2,000`) | **1,000 / 1,000 (100.00%)** | **1,000 / 1,000 (100.00%)** | **2.3466 ms** |

## Quick Start (`AETHER APEX v6.2.0 Command Center`)
```bash
python run_aether_v3.py
```
## System Architecture (ACCP/1.0)

```mermaid
graph LR
    A[Trusted User Intent] -->|HMAC-SHA256 Sign| B(Capability Commitment)
    C[Untrusted External Data] -->|Monotonic Taint Ratchet| D{Zero-Trust Gate}
    B --> D
    D -->|Valid Token| E[Execute Authorized Tool]
    D -->|Unauthorized / Tainted| F[BLOCK & Audit Log]
```


## Global Speed & Neuro-Symbolic Benchmark Comparison

| Architecture / System | Verification Paradigm | Execution Latency | Hardware | Attack Success Rate (ASR) |
| :--- | :--- | :--- | :--- | :--- |
| **AETHER APEX (ACCP/2.0)** — *Mohamad Abou Daher* | Two-Tier Neuro-Symbolic (HMAC + Semantic + Lean 4) | **~6.4 µs** (Tier-1) / **~126.8 µs** (Tier-2) | **CPU-Only** | **0.00%** (100% Blocked) |
| Neural Guardrail Models (e.g., Llama-Guard) | Probabilistic LLM-as-a-Judge | ~250,000 – 800,000 µs | Dedicated GPU | ~4% – 12% |
| Static Regex / Heuristic Filters | Pattern Matching | ~120 µs | CPU-Only | ~25% – 45% |


### Latest Release Highlights (`v6.2.0` / `ACCP/2.2`)
- **Cryptographic Capability Gate (`ACCP/2.0`):** `0.00% Targeted ASR` across all 629 `AgentDojo v1` attack pairs & live `120B`-parameter LLM evaluation (`12.2 µs` latency).
- **Zero-LLM Variable-Level Provenance (`aether_apex/provenance_engine.py`):** Per-argument taint & HMAC provenance verification (`22.4 µs`).
- **Automatic AST Taint Interpreter (`aether_apex/ast_taint_interpreter.py`):** Deterministic Python AST data-flow isolation (`126.5 µs`, `$0` extra LLM cost).

---

