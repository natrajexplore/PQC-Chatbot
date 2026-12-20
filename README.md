# PQC Chatbot (Post-Quantum Cryptography Assistant)

An adaptive, grounded **Post-Quantum Cryptography (PQC)** learning, verification, and configuration-auditing assistant built for **Cisco IOS-XE, Cisco ISE, and multi-vendor network/enterprise stacks** (`Arista EOS`, `FortiOS`, `Junos`, `PAN-OS`).

It combines:
- **Version-tagged Hybrid RAG** (BM25 + dense vector similarity with Reciprocal Rank Fusion) over a 7-part plain-English-to-advanced curriculum and 6 pluggable vendor packs.
- **TypeSafe AI Jev (`jev-latest`) System One Routing** for zero-hallucination, strictly cited grounded answers—no generative chat LLM required.
- **Optional OpenAI-Compatible LLM Mode** (local Ollama, remote API, or future vLLM) switched purely via environment variables.
- **Mandatory MCP Verification Tools** for support-matrix lookups, config auditing, documentation search, and `show` output readiness checks.

---

## Architecture

```text
User Query (+ optional vendor / product / os_version / config / show output)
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
                    |
                    v
  FastAPI Backend (/health, /meta, /chat, /audit, /readiness)
                    |
                    v
              Streamlit UI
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

1. Create and activate a virtual environment, then install dependencies:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -e ".[dev]"
   ```
2. Configure `.env` from `.env.example`:
   ```powershell
   Copy-Item .env.example .env
   ```
3. Build the local hybrid RAG index (`data/index/chunks.json`, gitignored):
   ```powershell
   python -m src.rag.cli --rebuild
   ```
4. Start the FastAPI backend:
   ```powershell
   uvicorn src.api.app:app --reload --port 8000
   ```
5. Start the Streamlit UI (in a second terminal):
   ```powershell
   streamlit run src/ui/app.py
   ```

---

## API Endpoints

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Service liveness check |
| `GET` | `/meta` | Available levels (`scratch`, `intermediate`, `advanced`), vendors, and products |
| `POST` | `/chat` | Adaptive PQC tutoring + Jev/LLM routing + mandatory MCP checks + citations |
| `POST` | `/audit` | Rules-based cryptographic audit for pasted device/TLS/IPsec config snippets |
| `POST` | `/readiness` | Parses pasted `show` command output for OS version and PQC readiness gaps |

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

Current verified baseline:
- **Unit tests**: `24/24` passing (config, knowledge/RAG, MCP tools, Jev client & grounded mode, orchestrator & API service)
- **Offline evals**: `11/11` retrieval recall@k, `5/5` matrix precision, `3/3` audit exact match

---

## Project Structure

```text
data/
  curriculum/          # 7 plain-English-to-advanced PQC markdown docs
  vendor_packs/        # cisco_ios_xe, cisco_ise, arista_eos, fortios, junos, panos
evals/                 # golden_dataset.json & offline eval runner
mcp_servers/           # pqc_docs_mcp, support_matrix_mcp, config_audit_mcp, readiness_mcp
openspec/              # OpenSpec proposals, specs, designs, and tasks
src/
  api/                 # FastAPI app & service layer
  orchestrator/        # TutorOrchestrator, TypeSafeJevClient, OpenAI-compatible LLM client
  rag/                 # Markdown loader, front-matter parser, hybrid BM25+dense retriever
  ui/                  # Streamlit frontend
tests/                 # Unit & integration tests
```

## License

See [LICENSE](LICENSE).
