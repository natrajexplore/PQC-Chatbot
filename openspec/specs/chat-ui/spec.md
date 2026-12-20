# chat-ui Specification

## Purpose

Provides a lightweight web interface for interactive PQC learning, vendor and level scoping, configuration or CLI-output inspection, and transparent display of citations and audit findings.

## Requirements

### Requirement: Level and vendor scope controls
The UI SHALL allow users to select their learning level (`scratch`, `intermediate`, `advanced`), vendor/product focus (defaulting to Cisco IOS-XE / Cisco ISE alongside multi-vendor options), and optional OS version before sending messages.

#### Scenario: Changing level and vendor focus
- **WHEN** a user switches level to `advanced` and selects `Cisco IOS-XE`
- **THEN** subsequent chat requests carry those parameters to the orchestrator

### Requirement: Config and show-output inspection panel
The UI SHALL provide a dedicated input mode or panel for pasting network configurations or read-only `show` command outputs to trigger `config-audit-mcp` or `readiness-mcp` analysis.

#### Scenario: Submitting a config for audit
- **WHEN** a user pastes a Cisco IOS-XE crypto configuration into the inspection panel and submits it
- **THEN** the UI displays structured audit findings grouped by severity with matched lines and remediation guidance

### Requirement: Citation and tool-trace visibility
The UI SHALL render source citations and indicate which MCP verification tools ran for each assistant response.

#### Scenario: Viewing assistant response metadata
- **WHEN** the assistant replies after running `support-matrix-mcp` and `pqc-docs-mcp`
- **THEN** the UI displays the tool badges and clickable or expandable citation entries beneath the answer
