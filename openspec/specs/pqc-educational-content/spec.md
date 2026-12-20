# pqc-educational-content Specification

## Purpose

Provides plain-English, standards-grounded Post-Quantum Cryptography educational content—myth-busting, a standalone glossary, standards/deadline timelines, and a general migration checklist—for accurate retrieval across beginner and cross-stack queries.

## Requirements

### Requirement: Plain-English myth-busting content is indexed for scratch queries
The knowledge base SHALL include a `scratch`-level document explaining what quantum computers break (RSA, ECC, DH) versus what stays largely safe (AES-256, SHA-384/512) and addressing common PQC misconceptions.

#### Scenario: Retrieve what-breaks-vs-safe explanation
- **WHEN** a user queries whether quantum computers break AES-256 or RSA
- **THEN** hybrid retrieval returns the myth-busting document within the top 3 results with `level=scratch` and valid provenance metadata

#### Scenario: Retrieve misconception clarification
- **WHEN** a user queries common post-quantum cryptography myths (e.g., whether PQC requires a quantum computer to run)
- **THEN** hybrid retrieval returns the myth-busting section clarifying that PQC runs on classical hardware

### Requirement: Standalone PQC glossary is indexed for term lookups
The knowledge base SHALL include a `scratch`-level glossary document defining core PQC terminology (Q-Day, CRQC, HNDL, KEM, ML-KEM, ML-DSA, SLH-DSA, FN-DSA, crypto-agility, hybrid mode, PPK, CNSA 2.0, and CBOM).

#### Scenario: Lookup core PQC term definition
- **WHEN** a user queries the definition of a core PQC term such as `CBOM` or `FN-DSA`
- **THEN** hybrid retrieval returns the glossary chunk containing that definition within the top 3 results

### Requirement: Standards and migration timelines are indexed for planning queries
The knowledge base SHALL include an `intermediate`-level reference document summarizing NIST FIPS 203/204/205 (and draft/upcoming FIPS 206), NSA CNSA 2.0 targets, and CISA/NIST transition milestones.

#### Scenario: Query PQC standards and deadlines
- **WHEN** a user queries NIST PQC deadlines or CNSA 2.0 transition timelines
- **THEN** hybrid retrieval returns the timeline document within the top 3 results with `level=intermediate` and standards metadata

### Requirement: General enterprise migration checklist extends beyond network CLI
The knowledge base SHALL include an `intermediate`-level checklist document covering non-network-CLI domains: TLS, SSH, PKI/certificates, code/firmware signing, and data-at-rest cryptographic inventories (CBOM).

#### Scenario: Query cross-stack migration checklist
- **WHEN** a user queries a general PQC migration checklist for TLS, SSH, PKI, and code signing
- **THEN** hybrid retrieval returns the general migration checklist document within the top 3 results with `vendor=all` and `product=general`

### Requirement: Educational documents satisfy loader metadata schema and eval coverage
Every new educational markdown document SHALL include required front-matter keys (`title`, `level`, `standard`, `source_id`, `vendor`, `product`, `os_version`) and be covered by retrieval evaluation cases in the golden dataset.

#### Scenario: Validate front-matter and golden evaluation pass
- **WHEN** the curriculum test suite and offline evaluation runner execute after rebuilding the index
- **THEN** all curriculum front-matter checks pass and all new retrieval cases match their expected `source_id` within `top_k`
