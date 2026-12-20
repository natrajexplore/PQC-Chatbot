# Proposal

## Why

Network and security engineers need to understand Post-Quantum Cryptography (PQC) from first principles through production configuration across multi-vendor devices, starting with Cisco IOS-XE and Cisco ISE. Generic LLM chatbots routinely hallucinate CLI commands, confuse RFC drafts with shipping OS support, and miss deprecated ciphers in real configs. This change introduces an adaptive, laptop-friendly PQC chatbot grounded in version-tagged hybrid RAG and mandatory MCP verification tools so engineers get accurate, level-appropriate guidance and deterministic config checks.

## What Changes

- Introduce a greenfield Python-based PQC chatbot application sized for a 32 GB RAM Windows laptop, using an OpenAI-compatible LLM adapter (local Ollama/quantized 7B–8B model or hosted API) so **vLLM is deferred for now** and can be plugged in later via configuration only.
- Add a curated, version-tagged **hybrid RAG knowledge base** (dense + BM25) covering PQC fundamentals (Scratch -> Intermediate -> Advanced), NIST FIPS 203/204/205, CNSA 2.0, RFC 8784/9370, with priority coverage for **Cisco IOS-XE** and **Cisco ISE**, plus a pluggable multi-vendor pack structure (Juniper Junos, Palo Alto PAN-OS, Fortinet FortiOS, Arista EOS).
- Add **mandatory MCP tool servers** for deterministic, version-aware verification:
  - `pqc-docs-mcp` — metadata-filtered hybrid search over curated PQC and vendor docs.
  - `support-matrix-mcp` — exact OS release to PQC feature/standard lookup.
  - `config-audit-mcp` — static linting of pasted/generated IOS-XE, ISE, and multi-vendor crypto configs (PPK, IKEv2, weak cipher/RSA/SHA-1/DH-14 flags).
  - `readiness-mcp` — parsing of pasted `show version` / `show crypto` output into a PQC & CNSA 2.0 readiness scorecard.
- Add an **adaptive tutor orchestrator** that tailors explanations to the learner's level, executes the MCP tool-calling loop, and enforces version-citation guardrails before emitting CLI snippets.
- Add a **lightweight web chat UI** with difficulty-level selector, vendor/product filter, config/show-output paste panel, and structured citation and audit views.
- Add a **golden evaluation suite** covering PQC theory accuracy, Cisco IOS-XE/ISE CLI validity, support-matrix precision, and groundedness/citation checks.

## Capabilities

### New Capabilities
- `pqc-knowledge-rag`: Version-tagged hybrid retrieval (dense embeddings + BM25) and pluggable vendor documentation packs covering PQC standards, Cisco IOS-XE, Cisco ISE, and multi-vendor devices.
- `pqc-mcp-tools`: Mandatory MCP servers providing filtered document search, OS version PQC support matrix lookups, static crypto config auditing, and pasted `show` output readiness scoring.
- `adaptive-tutor-orchestrator`: OpenAI-compatible LLM orchestration with Scratch/Intermediate/Advanced tutoring flows, MCP tool-calling loop, and anti-hallucination version-citation guardrails.
- `chat-ui`: Lightweight web chat interface supporting level selection, vendor scoping, config/output inspection, and citation/audit rendering.

### Modified Capabilities
None (greenfield project; no existing specs).

## Impact

- Creates a new Python project layout in `D:\Gen AI Program\PQC_Chatbot` (`src/`, `data/`, `mcp_servers/`, `evals/`, `tests/`).
- No existing code, APIs, or specs are modified.
- Runtime footprint targets ~7–12 GB RAM total on Windows (or ~1–3 GB RAM if using a remote OpenAI-compatible API).
- **Out of scope for this change**: Running vLLM natively (deferred until a Linux/WSL2 NVIDIA GPU host is targeted), live read/write SSH/NETCONF/RESTCONF device connections, and production device mutation.
