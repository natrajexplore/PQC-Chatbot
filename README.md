# PQC Chatbot (Cisco IOS-XE, Cisco ISE & Multi-Vendor)

An adaptive Post-Quantum Cryptography (PQC) learning and configuration assistant built for a 32 GB RAM Windows laptop. It combines version-tagged hybrid RAG (BM25 + dense vector similarity with Reciprocal Rank Fusion), mandatory MCP verification tools, and an OpenAI-compatible LLM adapter (local Ollama today, remote API or future vLLM later via environment variables only).

## Quick Start

1. Copy `.env.example` to `.env` and configure your OpenAI-compatible LLM endpoint (`LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY`).
2. Install dependencies:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -e ".[dev]"
   ```
3. Build the local hybrid RAG index:
   ```powershell
   python -m src.rag.cli --rebuild
   ```
4. Run the FastAPI backend:
   ```powershell
   uvicorn src.api.app:app --reload --port 8000
   ```
5. Run the Streamlit UI (in a second terminal):
   ```powershell
   streamlit run src/ui/app.py
   ```

## Adding a New Vendor Pack

Create a directory under `data/vendor_packs/multi_vendor/<vendor_name>/` containing:
- `docs/*.md` with front-matter keys: `title`, `level`, `standard`, `source_id`, `vendor`, `product`, `os_version`
- `support_matrix.yaml` with `vendor`, `product`, `last_verified`, `source_url`, and `entries`
- `audit_rules.yaml` with `vendor`, `product`, and `rules`

Then rebuild the index:
```powershell
python -m src.rag.cli --rebuild
python -m src.rag.cli --query "RFC 8784" --vendor <vendor> --product <product>
```

## Running Tests & Offline Evaluations

```powershell
python -m unittest discover -s tests -v
python -m evals.run_evals
```

## Deferred vLLM Migration

To switch from local Ollama to a remote vLLM server later, update `.env`:
```env
LLM_BASE_URL=http://<your-vllm-host>:8000/v1
LLM_MODEL=<your-served-model>
LLM_API_KEY=<token-if-configured>
```
No orchestrator code changes are required.
