# PQC Chatbot (Post-Quantum Cryptography Assistant)

An adaptive, grounded **Post-Quantum Cryptography (PQC)** learning, verification, and configuration-auditing assistant built for **Cisco IOS-XE, Cisco ISE, and multi-vendor network/enterprise stacks** (`Arista EOS`, `FortiOS`, `Junos`, `PAN-OS`).

It combines:
- **Modern React + Vite Frontend** (`frontend/`) with a dark quantum-security workspace, quick-start prompt chips, Markdown + copyable code blocks, live backend health & Jev mode indicators, collapsible citations drawers, and a Config & Readiness Inspector with sample loaders and a `0–100` readiness gauge.
- **Version-tagged Hybrid RAG** (BM25 + dense vector similarity with Reciprocal Rank Fusion) over a 7-part plain-English-to-advanced curriculum and 6 pluggable vendor packs.
- **TypeSafe AI Jev (`jev-latest`) System One Routing** for zero-hallucination, strictly cited grounded answers—no generative chat LLM required.
- **Optional OpenAI-Compatible LLM Mode** (local Ollama, remote API, or future vLLM) switched purely via environment variables.
- **Mandatory MCP Verification Tools** for support-matrix lookups, config auditing, documentation search, and `show` output readiness checks.

---

## Architecture

```text
React + Vite Frontend (http://127.0.0.1:5173)
  * PQC Tutor Chat (level pills, vendor scope, prompt chips, citations)
  * Config & Readiness Inspector (sample loaders, findings, 0-100 gauge)
                                |
                    /api proxy  |  (CORS enabled on FastAPI)
                                v
FastAPI Backend (http://127.0.0.1:8000)
  * /health  /meta  /chat  /audit  /readiness  /docs
                                |
                                v
              +-----------------------------------+
              |  TutorOrchestrator                |
              |  (ORCHESTRATOR_MODE: auto|jev|llm)|
              +-----------------------------------+
                    |                       |
   [mode: jev]      v                       v     [mode: llm]
  +--------------------------+   +----------------------------+
  | TypeSafe Jev (System One)|   | OpenAI-Compatible LLM      |
  | POST /v1/systemone       |   | (Ollama / API / vLLM)      |
  | * intent classification  |   | * prose synthesis over     |
  | * feature hint detection |   |   verified MCP context     |
  | * config guidance flag   |   +----------------------------+
  +--------------------------+
                    |
                    v
  +----------------------------------------------------------+
  | Mandatory MCP Verification Layer                         |
  |  * support-matrix-mcp  (OS version / feature verdicts)   |
  |  * pqc-docs-mcp        (hybrid RAG + provenance)         |
  |  * config-audit-mcp    (weak/legacy crypto rule engine)  |
  |  * readiness-mcp       (show output PQC readiness check) |
  +----------------------------------------------------------+
```

---

## Knowledge Base & Curriculum

### Core Curriculum (`data/curriculum/`)

| File | Source ID | Level | Topics Covered |
| :--- | :--- | :--- | :--- |
| `01_scratch_fundamentals.md` | `pqc-curriculum-scratch-01` | `scratch` | Q-Day, HNDL, AES/SHA + Grover, FIPS 203/204/205 |
| `02_intermediate_agility_cnsa2.md` | `pqc-curriculum-intermediate-01` | `intermediate` | Crypto-agility, hybrid mode, RFC 8784/9370, CNSA 2.0 |
| `03_advanced_migration_runbook.md` | `pqc-curriculum-advanced-01` | `advanced` | IKEv2 mechanics, key/signature byte sizes, MTU, rollout |
| `04_scratch_myths_and_reality.md` | `pqc-curriculum-myths-01` | `scratch` | What breaks (RSA/ECC/DH) vs. what stays safe (AES-256/SHA-384), common myths |
| `05_scratch_glossary.md` | `pqc-curriculum-glossary-01` | `scratch` | 13 standalone definitions (Q-Day, CRQC, HNDL, KEM, ML-KEM, ML-DSA, SLH-DSA, FN-DSA, CBOM, etc.) |
| `06_intermediate_standards_timeline.md` | `pqc-curriculum-timeline-01` | `intermediate` | Finalized FIPS 203/204/205 vs. Draft FIPS 206, NIST IR 8547 (2024/2030/2035), CNSA 2.0 (2025–2033), CISA |
| `07_intermediate_migration_checklist.md` | `pqc-curriculum-checklist-01` | `intermediate` | Cross-stack checklist: Data-at-Rest/CBOM, TLS, SSH, PKI/certificates, code/firmware signing |

### Vendor Packs (`data/vendor_packs/`)
- **Primary**: `cisco_ios_xe`, `cisco_ise`
- **Multi-vendor**: `arista_eos`, `fortios`, `junos`, `panos`

---

## Configuration (`.env`)

Copy `.env.example` to `.env` (`.env` is gitignored—never commit API keys):

### Option 1: TypeSafe AI Jev-Only Mode (Default when `TYPESAFE_API_KEY` is set)
Jev is a **System One decision model** (`POST /v1/systemone`) that returns structured intent/feature routing decisions. In `jev` mode, the orchestrator synthesizes strictly cited, zero-hallucination responses directly from verified RAG chunks and MCP outputs.

```env
ORCHESTRATOR_MODE=auto
TYPESAFE_API_KEY=your-typesafe-api-key
TYPESAFE_BASE_URL=https://api.typesafe.ai
TYPESAFE_MODEL=jev-latest
```

> If your TypeSafe key is US-region scoped, set `TYPESAFE_BASE_URL=https://api.us.typesafe.ai`. If Jev is temporarily unreachable, the orchestrator gracefully falls back to local keyword routing while still returning verified RAG/MCP results.

### Option 2: OpenAI-Compatible LLM Mode (Ollama / Remote API / Future vLLM)
Set `ORCHESTRATOR_MODE=llm` (or omit `TYPESAFE_API_KEY`) to route prose generation through any OpenAI-compatible `/v1/chat/completions` endpoint:

```env
ORCHESTRATOR_MODE=llm
LLM_BASE_URL=http://localhost:11434/v1
LLM_MODEL=qwen2.5:7b-instruct
LLM_API_KEY=ollama
LLM_TIMEOUT_SECONDS=60
```

For a future remote **vLLM** server, update only `LLM_BASE_URL`, `LLM_MODEL`, and `LLM_API_KEY`—no orchestrator code changes are required.

---

## Quick Start

### Prerequisites
- **Python 3.11+**
- **Node.js LTS** (for the React + Vite frontend)

### 1. Backend Setup (Terminal 1)
```powershell
# Install Python dependencies
python -m pip install fastapi uvicorn pydantic pyyaml httpx rank-bm25

# Configure environment
Copy-Item .env.example .env

# Build the local hybrid RAG index (data/index/chunks.json, gitignored)
python -m src.rag.cli --rebuild

# Start the FastAPI backend
python -m uvicorn src.api.app:app --host 127.0.0.1 --port 8000
```

### 2. Frontend Setup — React + Vite (Terminal 2)
```powershell
cd frontend
npm install
npm run dev
```

Open **`http://127.0.0.1:5173/`** in your browser. Vite automatically proxies `/api/*` requests to `http://127.0.0.1:8000`.

---

## Frontend Highlights (`frontend/`)

- **PQC Tutor Chat**
  - Live backend status indicator and active routing mode badge (`TypeSafe Jev · jev-latest` or `LLM`)
  - Segmented learning-level selector (`Scratch` / `Intermediate` / `Advanced`) and dynamic vendor/product + OS version scope
  - **Dynamic 4-card quick-start suggestions** that automatically update for every combination of vendor/product (`Cisco IOS-XE`, `Cisco ISE`, `Juniper Junos`, `Palo Alto PAN-OS`, `Fortinet FortiOS`, `Arista EOS`, `All Vendors`) and learning level (`scratch` / `intermediate` / `advanced`)
  - Rich Markdown renderer with copyable fenced code blocks, Support Matrix verdict badges (`SUPPORTED` / `PARTIAL` / `UNSUPPORTED` / `UNKNOWN`), guardrail warning banners, MCP tool trace pills, and collapsible **Sources & Citations** drawers
- **Config & Readiness Inspector**
  - **Crypto Audit (`config-audit-mcp`)**: one-click sample weak config, line-numbered findings cards, severity badges, and remediation guidance
  - **Readiness Score (`readiness-mcp`)**: one-click sample `show version`, visual `0–100` score gauge, detected key-value chips, missing-field warnings, and copyable read-only CLI commands

---

## API Endpoints

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Service liveness check |
| `GET` | `/meta` | Available levels, active mode (`jev`/`llm`), Jev/LLM metadata, and vendor products |
| `POST` | `/chat` | Adaptive PQC tutoring + Jev/LLM routing + mandatory MCP checks + citations |
| `POST` | `/audit` | Rules-based cryptographic audit for pasted device/TLS/IPsec config snippets |
| `POST` | `/readiness` | Parses pasted `show` command output for OS version and PQC readiness gaps |
| `GET` | `/docs` | Interactive OpenAPI / Swagger documentation |

---

## Adding a New Vendor Pack

Create a directory under `data/vendor_packs/multi_vendor/<vendor_name>/` containing:
- `docs/*.md` with YAML front-matter keys: `title`, `level`, `standard`, `source_id`, `vendor`, `product`, `os_version`
- `support_matrix.yaml` with `vendor`, `product`, `last_verified`, `source_url`, and `entries`
- `audit_rules.yaml` with `vendor`, `product`, and `rules`

Then rebuild and smoke-test the index:
```powershell
python -m src.rag.cli --rebuild
python -m src.rag.cli --query "RFC 8784" --vendor <vendor> --product <product>
```

---

## Testing & Offline Evaluations

```powershell
python -m unittest discover -s tests -v
python -m evals.run_evals
```

Verified baseline:
- **Unit tests**: `24/24` passing (config, knowledge/RAG, MCP tools, Jev client & grounded mode, orchestrator & API service)
- **Offline evals**: `11/11` retrieval recall@k, `5/5` matrix precision, `3/3` audit exact match
- **Frontend proxy verification**: `/api/health`, `/api/meta`, and `/api/chat` verified live through Vite (`127.0.0.1:5173`) → FastAPI (`127.0.0.1:8000`) → TypeSafe Jev (`jev-latest`)

---

## OpenSpec Capabilities (`openspec/specs/`)

All completed changes (`pqc-chatbot-mvp` and `enrich-pqc101-knowledge-base`) have been synced and archived under `openspec/changes/archive/`. The project's durable specifications cover 5 capabilities (20 requirements):

| Spec | Requirements | Purpose |
| :--- | :---: | :--- |
| `adaptive-tutor-orchestrator` | 4 | Level-adaptive tutoring, environment-driven routing, mandatory MCP calls, and grounded citations |
| `chat-ui` | 3 | Level/vendor scope controls, config/readiness inspector, and citation + tool-trace visibility |
| `pqc-knowledge-rag` | 4 | Hybrid BM25 + dense retrieval, metadata filtering, provenance, and pluggable vendor packs |
| `pqc-mcp-tools` | 4 | `pqc-docs-mcp`, `support-matrix-mcp`, `config-audit-mcp`, and `readiness-mcp` |
| `pqc-educational-content` | 5 | Plain-English myth-busting, glossary, standards/deadline timeline, and cross-stack migration checklist |

Validate specs anytime with:
```powershell
openspec validate --specs
```

---

## Project Structure

```text
data/
  curriculum/          # 7 plain-English-to-advanced PQC markdown docs
  vendor_packs/        # cisco_ios_xe, cisco_ise, arista_eos, fortios, junos, panos
evals/                 # golden_dataset.json & offline eval runner
frontend/              # React + Vite frontend (App.jsx, InspectorView, MarkdownRenderer)
mcp_servers/           # pqc_docs_mcp, support_matrix_mcp, config_audit_mcp, readiness_mcp
openspec/
  specs/               # 5 synced & validated capability specs (20 requirements)
  changes/archive/     # Archived changes (pqc-chatbot-mvp, enrich-pqc101-knowledge-base)
src/
  api/                 # FastAPI app (CORS, OpenAPI) & service layer (auto Jev/LLM mode)
  orchestrator/        # TutorOrchestrator, TypeSafeJevClient, OpenAI-compatible LLM client
  rag/                 # Markdown loader, front-matter parser, hybrid BM25+dense retriever
tests/                 # Unit & integration tests
```

## License

See [LICENSE](LICENSE).
