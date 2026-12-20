# Tasks

## 1. Plain-English Scratch Content

- [x] 1.1 Create `data/curriculum/04_scratch_myths_and_reality.md` (`source_id: pqc-curriculum-myths-01`, `level: scratch`, `vendor: all`, `product: general`, `os_version: all`) covering what quantum computers break (RSA, ECC, DH via Shor) vs. what stays safe (AES-256, SHA-384/512 via Grover) and common PQC misconceptions (e.g., PQC runs on classical hardware); verify front-matter passes `parse_front_matter` with all required keys.
- [x] 1.2 Create `data/curriculum/05_scratch_glossary.md` (`source_id: pqc-curriculum-glossary-01`, `level: scratch`, `vendor: all`, `product: general`, `os_version: all`) with compact `###` subheadings defining Q-Day, CRQC, HNDL, KEM, ML-KEM, ML-DSA, SLH-DSA, FN-DSA, crypto-agility, hybrid mode, PPK, CNSA 2.0, and CBOM; verify every chunk stays within ~900 chars and front-matter is valid.

## 2. Intermediate Reference & Migration Content

- [x] 2.1 Create `data/curriculum/06_intermediate_standards_timeline.md` (`source_id: pqc-curriculum-timeline-01`, `level: intermediate`, `vendor: all`, `product: general`, `os_version: all`) distinguishing finalized NIST standards (FIPS 203, 204, 205) from draft/upcoming standards (FIPS 206 / FN-DSA), listing NSA CNSA 2.0 and CISA/NIST transition milestones, and noting the review date; verify front-matter and chunk sizes.
- [x] 2.2 Create `data/curriculum/07_intermediate_migration_checklist.md` (`source_id: pqc-curriculum-checklist-01`, `level: intermediate`, `vendor: all`, `product: general`, `os_version: all`) with distinct `##` sections for TLS, SSH, PKI/certificates, code/firmware signing, and data-at-rest inventories (CBOM); verify front-matter and chunk sizes.

## 3. Evaluations, Index Rebuild & Verification

- [x] 3.1 Add retrieval test cases for `pqc-curriculum-myths-01`, `pqc-curriculum-glossary-01`, `pqc-curriculum-timeline-01`, and `pqc-curriculum-checklist-01` to `evals/golden_dataset.json`, and add assertions in `tests/test_knowledge_and_rag.py` verifying retrieval of each new document (including `level` and `product` metadata) without regressing existing cases.
- [x] 3.2 Rebuild the local hybrid RAG index (`python -m src.rag.cli --rebuild`) and verify all unit tests (`python -m unittest discover -s tests -v`) and offline evaluations (`python -m evals.run_evals`) pass.
