# Tasks

## 1. Project Scaffolding & Configuration

- [x] 1.1 Create the repository layout (`src/`, `mcp_servers/`, `data/curriculum/`, `data/vendor_packs/`, `evals/`, `tests/`) and `pyproject.toml` with core dependencies; verify the package installs cleanly in a Python virtual environment.
- [x] 1.2 Add `.env.example`, `.gitignore` (ignoring `data/index/` and `.env`), and `src/config.py` loading `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY`, and data paths; verify unit tests confirm default and overridden env configuration load correctly.

## 2. Curated Knowledge Base & Hybrid RAG

- [x] 2.1 Author starter PQC curriculum markdown docs under `data/curriculum/` covering Scratch (Q-day, HNDL, FIPS 203/204/205), Intermediate (crypto-agility, hybrid mode, CNSA 2.0), and Advanced (migration runbooks, RFC 8784/9370); verify every file includes required front-matter metadata (`title`, `level`, `standard`, `source_id`).
- [x] 2.2 Author priority vendor packs for `cisco_ios_xe` and `cisco_ise` plus pluggable starter packs under `data/vendor_packs/multi_vendor/` (Junos, PAN-OS, FortiOS, Arista EOS) with `support_matrix.yaml`, `audit_rules.yaml`, and version-tagged docs; verify YAML schema validation passes for all packs.
- [x] 2.3 Implement document chunking, metadata extraction, local persistent vector store + `rank-bm25` index, and Reciprocal Rank Fusion retriever under `src/rag/`; verify unit tests confirm exact CLI/RFC queries, conceptual queries, metadata filtering, empty-filter handling, and provenance fields.
- [x] 2.4 Document how to add a new vendor pack and rebuild the index in `README.md`; verify the documented re-indexing command succeeds and makes a newly added pack searchable.

## 3. Mandatory MCP Tool Servers

- [x] 3.1 Implement `mcp_servers/pqc_docs_mcp/` wrapping filtered hybrid retrieval with provenance fields; verify unit tests cover filtered search (`product=ise`) and empty results.
- [x] 3.2 Implement `mcp_servers/support_matrix_mcp/` loading YAML support matrices with `last_verified` and `source_url` metadata; verify unit tests cover known supported Cisco IOS-XE releases, partial/unsupported entries, and `unknown` fallback behavior.
- [x] 3.3 Implement `mcp_servers/config_audit_mcp/` evaluating YAML-driven static lint rules for deprecated algorithms and missing PQC-readiness controls (Cisco IOS-XE, Cisco ISE, and multi-vendor); verify unit tests cover SHA-1/weak-DH/RSA-only findings and empty/non-config input handling.
- [x] 3.4 Implement `mcp_servers/readiness_mcp/` parsing pasted `show version` / `show crypto` CLI outputs against the support matrix; verify unit tests cover complete IOS-XE output and incomplete output missing version/crypto sections.

## 4. Adaptive Tutor Orchestrator & FastAPI Backend

- [x] 4.1 Implement the OpenAI-compatible LLM client adapter in `src/orchestrator/llm_client.py` with timeout and unreachable-endpoint error handling; verify unit tests with mocked responses confirm base URL/model switching and graceful error messages.
- [x] 4.2 Implement the MCP tool client wrapper (supporting `stdio` and in-process fallback for Windows reliability) and adaptive tutor prompt templates for `scratch`, `intermediate`, and `advanced` levels in `src/orchestrator/`; verify unit tests confirm level-specific prompt selection and mandatory pre-flight MCP calls for vendor config requests.
- [x] 4.3 Implement FastAPI endpoints (`/chat`, `/audit`, `/readiness`, `/meta`) with Pydantic schemas, structured citations, tool traces, and version-citation guardrails; verify API integration tests (mocked LLM) pass for chat, unsupported-version guardrail, config audit, and readiness scoring.

## 5. Lightweight Web Chat UI

- [x] 5.1 Implement the Streamlit web UI in `src/ui/app.py` with level selector, vendor/product/OS-version controls, chat thread, dedicated config/show-output inspection panel, tool-trace badges, and expandable citation cards; verify the UI launches cleanly against the FastAPI backend and submits scoped requests.

## 6. Evaluation Suite & End-to-End Verification

- [x] 6.1 Create golden evaluation dataset and runner in `evals/` covering PQC theory across levels, Cisco IOS-XE/ISE CLI guidance, support-matrix precision, and citation groundedness; verify the deterministic eval checks (matrix precision, audit rules, retrieval recall@k) run and pass offline.
- [x] 6.2 Run full pytest suite and end-to-end smoke check across retrieval -> MCP tools -> FastAPI -> UI schema contracts; verify zero failures and confirm RAM footprint stays well within the 32 GB laptop budget.

## Workflow follow-up

- Archive `pqc-chatbot-mvp` after implementation and review are complete.
- Revisit a future `vllm-gpu-deployment` change when a Linux/WSL2 NVIDIA GPU host is available.
