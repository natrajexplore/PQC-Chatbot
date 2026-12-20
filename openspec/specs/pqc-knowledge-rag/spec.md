# pqc-knowledge-rag Specification

## Purpose

Provides version-tagged hybrid retrieval over curated Post-Quantum Cryptography standards and multi-vendor network documentation, prioritizing Cisco IOS-XE and Cisco ISE.

## Requirements

### Requirement: Hybrid retrieval combines semantic and exact-token matching
The system SHALL retrieve documentation chunks using both semantic vector similarity and lexical keyword matching so exact CLI commands, RFC numbers, and algorithm identifiers are accurately surfaced.

#### Scenario: Exact CLI and RFC query
- **WHEN** a user searches for `crypto ikev2 proposal RFC 8784 PPK`
- **THEN** the system returns matching Cisco IOS-XE and RFC 8784 chunks ranked ahead of unrelated conceptual documents

#### Scenario: Conceptual beginner query
- **WHEN** a user searches for "what is harvest now decrypt later"
- **THEN** the system returns beginner-level PQC threat explanation chunks with source metadata

### Requirement: Metadata filtering scopes retrieval results
The system SHALL filter retrieved chunks by optional `vendor`, `product`, `os_version`, `level` (`scratch`, `intermediate`, `advanced`), and `standard` metadata fields.

#### Scenario: Filter to Cisco IOS-XE advanced docs
- **WHEN** a query specifies `vendor=cisco`, `product=ios-xe`, and `level=advanced`
- **THEN** every returned chunk matches those metadata values and excludes Cisco ISE or beginner-only chunks

#### Scenario: No matching chunks for filter
- **WHEN** a query specifies a filter combination that matches zero indexed chunks
- **THEN** the system returns an empty result set and explicitly indicates no verified documentation matched

### Requirement: Every retrieved chunk includes provenance metadata
The system SHALL attach source document identifier, title, vendor/product, version scope, and section reference to every retrieved chunk.

#### Scenario: Inspecting retrieval output
- **WHEN** hybrid retrieval returns one or more chunks
- **THEN** each chunk includes non-empty source title, identifier, and version scope fields

### Requirement: Pluggable vendor documentation packs
The system SHALL load vendor knowledge packs from a structured directory schema so additional vendors can be indexed without modifying retrieval logic.

#### Scenario: Adding a new vendor pack
- **WHEN** a valid vendor pack directory (e.g., Juniper Junos or Palo Alto PAN-OS) containing documents and metadata is added and re-indexed
- **THEN** its chunks become searchable and filterable alongside Cisco IOS-XE and Cisco ISE packs
