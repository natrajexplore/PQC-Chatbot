# Proposal

## Why

The current PQC Chatbot curriculum (`data/curriculum/`) consists of three concise, engineer-focused markdown documents that move quickly into IPsec/IKEv2, CNSA 2.0, and vendor-specific CLI topics. Beginners and non-network stakeholders lack plain-English conceptual intuition, myth-busting ("what breaks vs. what stays safe"), a standalone PQC glossary, a unified NIST/NSA/CISA deadline timeline, and a general cross-stack migration checklist—gaps highlighted when comparing our knowledge base against plain-language educational primers like `pqc101.com`.

## What Changes

- Add four original, standards-grounded plain-English curriculum documents under `data/curriculum/` using the existing YAML front-matter schema (`title`, `level`, `standard`, `source_id`, `vendor`, `product`, `os_version`):
  - **Myth-Busting & What Breaks vs. What Stays Safe** (`level: scratch`) covering RSA/ECC vs. AES-256/SHA-384, Shor vs. Grover, and common quantum computing misconceptions.
  - **PQC Glossary** (`level: scratch`) providing crisp, standalone definitions of core terms (Q-Day, CRQC, HNDL, KEM, ML-KEM, ML-DSA, SLH-DSA, FN-DSA, crypto-agility, hybrid mode, PPK, CNSA 2.0, CBOM).
  - **Standards & Migration Timelines** (`level: intermediate`) summarizing NIST FIPS 203/204/205 (and draft/upcoming FIPS 206), NSA CNSA 2.0 targets, and CISA/NIST transition milestones.
  - **General Enterprise Migration Checklist** (`level: intermediate`) extending migration guidance beyond network CLI to TLS, SSH, PKI/certificates, code/firmware signing, and data-at-rest inventories (CBOM).
- Expand `evals/golden_dataset.json` with retrieval test cases for plain-English myth-busting, glossary lookup, timeline queries, and general migration checklist queries.
- Rebuild the local hybrid RAG index (`data/index/chunks.json`) and add unit tests verifying front-matter validity and retrieval accuracy for the new educational documents.

## Capabilities

### New Capabilities
- `pqc-educational-content`: Plain-English PQC educational knowledge base covering myth-busting, standalone glossary definitions, standards/migration timelines, and general enterprise migration checklists indexed for hybrid RAG retrieval and verified by golden evaluation cases.

### Modified Capabilities
<!-- No existing specs in openspec/specs/ yet (`pqc-chatbot-mvp` is complete but unarchived). No changes are required to existing retriever, MCP tool, orchestrator, or UI code behavior. -->

## Impact

- **Content**: New markdown files under `data/curriculum/` (automatically discovered by `src/rag/loader.py`).
- **Evals & Tests**: Updates to `evals/golden_dataset.json` and `tests/test_knowledge_and_rag.py`.
- **Index**: Rebuilt local `data/index/chunks.json` via `python -m src.rag.cli --rebuild` (gitignored).
- **Code / APIs / Dependencies**: None. No changes to `src/rag/`, `src/orchestrator/`, `src/api/`, `src/ui/`, `mcp_servers/`, or `pyproject.toml`.
