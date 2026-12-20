# pqc-mcp-tools Specification

## Purpose

Exposes mandatory Model Context Protocol (MCP) tools for deterministic PQC documentation lookup, OS version support verification, static crypto config auditing, and pasted device output readiness scoring.

## Requirements

### Requirement: Filtered documentation search MCP tool
The system SHALL expose a `pqc-docs-mcp` tool that executes metadata-filtered hybrid retrieval and returns ranked chunks with provenance fields.

#### Scenario: Successful tool invocation
- **WHEN** the orchestrator invokes `pqc-docs-mcp` with a query and `product=ise`
- **THEN** the tool returns structured JSON chunks scoped to Cisco ISE including source titles and version ranges

### Requirement: OS version PQC support matrix MCP tool
The system SHALL expose a `support-matrix-mcp` tool that deterministically maps a vendor, product, and OS release to supported, partial, or unsupported PQC features and standards.

#### Scenario: Known supported feature lookup
- **WHEN** `support-matrix-mcp` is queried for Cisco IOS-XE with a release known to support RFC 8784 PPK
- **THEN** it returns the exact support status, minimum version, standard reference, and caveats from the curated matrix

#### Scenario: Unknown release lookup
- **WHEN** `support-matrix-mcp` is queried for an OS version absent from the curated matrix
- **THEN** it returns `unknown` status and advises manual verification rather than guessing support

### Requirement: Static crypto configuration audit MCP tool
The system SHALL expose a `config-audit-mcp` tool that inspects pasted or generated network device configurations to flag deprecated cryptographic algorithms and missing PQC-readiness controls.

#### Scenario: Deprecated cipher detected in IOS-XE config
- **WHEN** a Cisco IOS-XE config snippet containing SHA-1, weak DH groups, or legacy RSA-only settings is passed to `config-audit-mcp`
- **THEN** the tool returns structured findings with severity, matched line, rationale, and recommended remediation

#### Scenario: Empty or unrecognized config input
- **WHEN** an empty or non-configuration string is submitted to `config-audit-mcp`
- **THEN** the tool returns a clear validation message with zero fabricated findings

### Requirement: Pasted device output readiness MCP tool
The system SHALL expose a `readiness-mcp` tool that parses pasted read-only CLI outputs (such as `show version` or `show crypto` summaries) into a PQC and CNSA 2.0 readiness scorecard.

#### Scenario: Valid show version and crypto output
- **WHEN** a user pastes Cisco IOS-XE `show version` and crypto summary text into `readiness-mcp`
- **THEN** the tool extracts detected platform/release info, matches support-matrix status, and outputs prioritized next steps

#### Scenario: Incomplete output pasted
- **WHEN** pasted output lacks version or cryptographic details
- **THEN** the tool marks missing fields explicitly and lists which read-only commands to run to complete the assessment
