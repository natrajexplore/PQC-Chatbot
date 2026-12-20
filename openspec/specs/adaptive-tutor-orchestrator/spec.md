# adaptive-tutor-orchestrator Specification

## Purpose

Orchestrates level-adaptive Post-Quantum Cryptography tutoring, OpenAI-compatible LLM inference, mandatory MCP tool execution, and version-grounded response guardrails.

## Requirements

### Requirement: OpenAI-compatible LLM backend configuration
The system SHALL communicate with the language model exclusively through an OpenAI-compatible client configured by environment variables (`LLM_BASE_URL`, `LLM_MODEL`, and optional `LLM_API_KEY`) so local runners or remote endpoints can be swapped without code changes.

#### Scenario: Switching from local runner to remote endpoint
- **WHEN** `LLM_BASE_URL` and `LLM_MODEL` are updated from a local Ollama endpoint to a remote OpenAI-compatible API or future vLLM server
- **THEN** chat requests route to the new backend without changing orchestrator code

#### Scenario: Unreachable LLM backend
- **WHEN** the configured LLM endpoint is unreachable or times out
- **THEN** the orchestrator returns a clear, actionable error response without crashing the server

### Requirement: Adaptive tutoring by learner level
The system SHALL adapt explanation depth, terminology, and configuration detail according to the selected level (`scratch`, `intermediate`, or `advanced`).

#### Scenario: Scratch-level explanation
- **WHEN** a user asks about ML-KEM (FIPS 203) with `level=scratch`
- **THEN** the response explains the core concept in plain language with minimal CLI syntax and suggests a next learning step

#### Scenario: Advanced-level configuration guidance
- **WHEN** a user asks to configure IKEv2 PPK on Cisco IOS-XE with `level=advanced`
- **THEN** the response invokes MCP verification tools, presents version-scoped CLI steps, and lists operational caveats

### Requirement: Mandatory MCP verification before emitting CLI guidance
The system SHALL invoke `support-matrix-mcp` and `pqc-docs-mcp` before presenting vendor-specific PQC configuration commands, and invoke `config-audit-mcp` when auditing or returning configuration snippets.

#### Scenario: Vendor config request triggers MCP lookup
- **WHEN** a user asks for a Cisco IOS-XE or Cisco ISE PQC configuration snippet
- **THEN** the orchestrator executes MCP documentation and support-matrix lookups before generating the final answer

#### Scenario: Unsupported or unknown version guardrail
- **WHEN** `support-matrix-mcp` reports `unsupported` or `unknown` for the requested OS version and feature
- **THEN** the response explicitly states the limitation and avoids presenting unverified CLI syntax as shipping support

### Requirement: Grounded source citations in responses
The system SHALL include source references (document title, standard/RFC, and OS version scope when applicable) derived from MCP tool outputs in technical answers.

#### Scenario: Technical answer includes citations
- **WHEN** the orchestrator answers a PQC standards or device-configuration question using retrieved chunks
- **THEN** the response includes a structured citations list matching the retrieved sources
