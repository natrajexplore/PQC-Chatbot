# Design

## Context

See `proposal.md` for motivation. Technically, `src/rag/loader.py` automatically discovers all `*.md` files under `data/curriculum/` via `rglob("*.md")`, requires YAML front-matter keys (`title`, `level`, `standard`, `source_id`), defaults optional keys (`vendor`, `product`, `os_version`), and splits bodies on `#`/`##`/`###` headings with a `max_chars=900` paragraph chunk ceiling. Existing tests in `tests/test_knowledge_and_rag.py` validate front-matter completeness across all curriculum files, and `evals/run_evals.py` scores retrieval against `evals/golden_dataset.json`.

## Goals / Non-Goals

**Goals:**
- Add four original, plain-English, standards-grounded markdown files under `data/curriculum/` with clean heading boundaries so each chunk stays concise and retrieves precisely under `max_chars=900`.
- Keep all metadata consistent with existing curriculum files (`vendor: all`, `product: general`, `os_version: all`).
- Expand `evals/golden_dataset.json` and `tests/test_knowledge_and_rag.py` to cover the four new source IDs.

**Non-Goals:**
- No verbatim copying from `pqc101.com`; all prose is original and grounded in public NIST/NSA/CISA standards.
- No changes to retriever ranking, chunking logic, MCP servers, orchestrator prompts, API routes, or Streamlit UI.
- No new Python dependencies.

## Decisions

1. **Four separate documents under `data/curriculum/` instead of expanding `01_scratch_fundamentals.md`**:
   - Files:
     - `04_scratch_myths_and_reality.md` (`source_id: pqc-curriculum-myths-01`, `level: scratch`)
     - `05_scratch_glossary.md` (`source_id: pqc-curriculum-glossary-01`, `level: scratch`)
     - `06_intermediate_standards_timeline.md` (`source_id: pqc-curriculum-timeline-01`, `level: intermediate`)
     - `07_intermediate_migration_checklist.md` (`source_id: pqc-curriculum-checklist-01`, `level: intermediate`)
   - *Rationale*: Keeps each `source_id` focused for clean attribution, targeted metadata filtering by `level`, and unambiguous `expected_source_id` evaluation in `evals/golden_dataset.json`.
   - *Alternative considered*: Folding everything into `01_scratch_fundamentals.md`. Rejected because it mixes `scratch` and `intermediate` content and blurs source provenance.

2. **Heading-per-topic chunking for the glossary and checklist**:
   - Group glossary definitions under compact `###` subheadings (under ~900 chars each) so BM25 + dense RRF returns the exact term chunk without pulling unrelated entries.
   - Use distinct `##` sections for TLS, SSH, PKI, code/firmware signing, and data-at-rest/CBOM in the migration checklist.

3. **Standards-verified phrasing for dates and status**:
   - Clearly distinguish finalized NIST standards (FIPS 203, FIPS 204, FIPS 205) from draft/upcoming standards (e.g., FIPS 206 / FN-DSA) and label target years in CNSA 2.0 / NIST / CISA guidance accurately.

## Risks / Trade-offs

- **Retrieval collision between `01_scratch_fundamentals.md` and new `scratch` docs** → Use distinct section headings and test both existing and new golden cases (`ret-scratch-hndl` must keep passing top-3 alongside the new cases).
- **Timeline drift as NIST/CNSA/CISA milestones evolve** → Include an explicit `Last reviewed` note and authoritative standard references inside `06_intermediate_standards_timeline.md` so future updates are localized to one file.
