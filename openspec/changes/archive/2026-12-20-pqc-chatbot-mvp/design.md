# Design

## Context

See `proposal.md` for motivation and scope. The repository is currently greenfield (`openspec/` only) on a **Windows laptop with 32 GB RAM** and no dedicated NVIDIA GPU requirement. Because vLLM requires Linux/WSL2 with GPU acceleration, this design defers vLLM and targets a lightweight, local-first Python architecture with an OpenAI-compatible LLM adapter.

## Goals / Non-Goals

**Goals:**
- Run comfortably inside 32 GB RAM on Windows (target ~7–12 GB with local 7B–8B quantized LLM via Ollama, or ~1–3 GB with a remote OpenAI-compatible API).
- Deliver high-accuracy PQC explanations and version-grounded Cisco IOS-XE / Cisco ISE guidance using hybrid RAG plus deterministic MCP tools.
- Keep vendor packs, OS support matrices, and audit rules data-driven so multi-vendor support (Junos, PAN-OS, FortiOS, Arista EOS) scales without rewriting orchestration code.
- Make future migration to vLLM a pure configuration change (`LLM_BASE_URL`, `LLM_MODEL`).

**Non-Goals:**
- Running or tuning vLLM in this phase (deferred until Linux/GPU hosting is available).
- Connecting to live network devices via SSH/NETCONF/RESTCONF or pushing config changes.
- Building a multi-tenant cloud deployment, authentication layer, or distributed vector cluster.

## Decisions

### 1. OpenAI-Compatible LLM Adapter (Deferred vLLM)
- **Decision**: Use the standard `openai` Python SDK pointed at `LLM_BASE_URL`, `LLM_MODEL`, and optional `LLM_API_KEY`.
- **Rationale**: Works identically against Ollama (`http://localhost:11434/v1`), llama.cpp server, hosted OpenAI-compatible APIs, and later vLLM (`http://<gpu-host>:8000/v1`).
- **Alternatives considered**: Hard-coding Ollama SDK or LangChain provider wrappers — rejected because swapping to vLLM later would require code changes.

### 2. Local Embedded Hybrid RAG (Chroma/LanceDB + BM25 via RRF)
- **Decision**: Use a local embedded vector store (e.g., LanceDB or Chroma persistent directory) paired with `rank-bm25` lexical scoring, merged with Reciprocal Rank Fusion (RRF), plus a lightweight CPU embedding model (`BAAI/bge-small-en-v1.5` or `sentence-transformers/all-MiniLM-L6-v2`).
- **Rationale**: Exact CLI tokens (`ikev2`, `ppk`, `RFC 8784`, `ML-KEM-768`, `ISE 3.x`) are frequently missed by pure dense embeddings; BM25 + RRF catches exact strings while staying under ~1.5 GB RAM with zero external DB services.
- **Alternatives considered**: Standalone Qdrant/Weaviate/Postgres+pgvector containers — rejected as unnecessary operational overhead for a single-user laptop MVP.

### 3. Four Focused MCP Servers (Python MCP SDK / FastMCP)
- **Decision**: Implement four modular MCP tools under `mcp_servers/`:
  1. `pqc-docs-mcp` — metadata-filtered hybrid retrieval.
  2. `support-matrix-mcp` — YAML/JSON-backed deterministic OS release capability lookup.
  3. `config-audit-mcp` — rule-based regex/AST-style static linter for crypto configs (Cisco IOS-XE, Cisco ISE, and pluggable multi-vendor rule files).
  4. `readiness-mcp` — parser for pasted `show version` / `show crypto` CLI outputs linked to the support matrix.
- **Rationale**: Keeps hallucination-prone lookups and compliance checks deterministic, independently unit-testable, and reusable by any MCP-compatible client (e.g., Claude Desktop, Cursor, or this chatbot).
- **Alternatives considered**: Plain Python helper functions inside the prompt — rejected because MCP provides strict schemas, tool-trace visibility, and portability.

### 4. Backend Orchestrator & Lightweight Web UI
- **Decision**: **FastAPI** backend handling `/chat`, `/audit`, `/readiness`, and `/meta` (levels, vendors, OS versions), paired with a lightweight **Chainlit or Streamlit** UI (or minimal static HTML/JS served by FastAPI — defaulting to **Streamlit** for rapid interactive inspection panels with minimal JS build overhead on Windows).
- **Rationale**: Fast installation on Windows, zero Node.js build step required, easy side-by-side layout for chat + config paste + structured audit cards + citation badges.
- **Alternatives considered**: React/Next.js frontend — heavier toolchain and slower iteration for an MVP; can be swapped later against the same FastAPI JSON API.

### 5. Proposed Repository Layout

```text
PQC_Chatbot/
  data/
    curriculum/            # Scratch / Intermediate / Advanced PQC markdown
    vendor_packs/
      cisco_ios_xe/        # Docs, metadata, support_matrix.yaml, audit_rules.yaml
      cisco_ise/           # Docs, metadata, support_matrix.yaml, audit_rules.yaml
      multi_vendor/        # Pluggable packs: junos, panos, fortios, arista_eos
    index/                 # Local embedded vector + BM25 index (gitignored)
  mcp_servers/
    pqc_docs_mcp/
    support_matrix_mcp/
    config_audit_mcp/
    readiness_mcp/
  src/
    config.py              # Env settings (LLM_BASE_URL, LLM_MODEL, paths)
    rag/                   # Chunking, ingestion, hybrid BM25 + dense + RRF
    orchestrator/          # Prompt templates, MCP client, tool loop, guardrails
    api/                   # FastAPI app & Pydantic schemas
    ui/                    # Streamlit web UI
  evals/                   # Golden Q&A, CLI accuracy, matrix & citation evals
  tests/                   # Unit & integration tests (mocked LLM for CI/offline)
```

### 6. High-Level Request Flow

```text
User (UI) --> FastAPI Orchestrator
                |
                +--> [1] support-matrix-mcp (OS version check)
                +--> [2] pqc-docs-mcp       (Hybrid RAG + provenance)
                +--> [3] config-audit-mcp   (if config snippet / audit)
                +--> [4] readiness-mcp      (if pasted show output)
                |
                v
     OpenAI-Compatible LLM (Ollama local / API / future vLLM)
                |
                v
   Grounded answer + citations + tool trace + structured findings
```

## Risks / Trade-offs

- **[Small local 7B–8B models struggle with strict tool calling]** -> Enforce explicit JSON/tool fallback parsing and run deterministic pre-flight MCP checks in the orchestrator when vendor/config/show-output intent is detected.
- **[Outdated or incomplete OS support matrix]** -> Store `last_verified` and `source_url` fields on every matrix entry; return `unknown` rather than extrapolating unverified releases.
- **[Windows `stdio` subprocess quirks with MCP]** -> Support an in-process Python tool adapter fallback or SSE/Streamable HTTP transport alongside `stdio` for clean Windows execution and testing.
- **[CPU embedding / ingestion latency]** -> Use a small embedding model (`all-MiniLM-L6-v2` or `bge-small-en-v1.5`) and cache the persisted index under `data/index/` so startup stays fast.
- **[Hallucinated IOS-XE / ISE CLI syntax]** -> Require version-citation prompt rules plus post-generation `config-audit-mcp` linting and golden evaluation tests.

## Open Questions

- None blocking implementation. Default `.env.example` will document both local Ollama (`http://localhost:11434/v1`) and remote OpenAI-compatible API settings so the user can choose at run time without changing code.
