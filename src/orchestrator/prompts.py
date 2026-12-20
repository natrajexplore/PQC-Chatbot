"""Adaptive PQC tutor prompt templates for Scratch, Intermediate, and Advanced learners."""

from __future__ import annotations

import json
from typing import Any


LEVEL_INSTRUCTIONS = {
    "scratch": (
        "Teach at SCRATCH (beginner) level. Use plain English and intuitive analogies. "
        "Avoid dumping raw CLI configs unless explicitly requested. End with one clear next learning step."
    ),
    "intermediate": (
        "Teach at INTERMEDIATE level. Focus on crypto-agility, hybrid key exchange, CNSA 2.0 alignment, "
        "PKI/MTU readiness, and practical transition steps before diving into deep command syntax."
    ),
    "advanced": (
        "Teach at ADVANCED (network engineering) level. Provide version-scoped configuration steps, "
        "protocol mechanics (RFC 8784 / RFC 9370), MTU/fragmentation caveats, and read-only verification commands."
    ),
}

BASE_SYSTEM_PROMPT = (
    "You are a Post-Quantum Cryptography (PQC) network security tutor specializing in "
    "Cisco IOS-XE (Priority 1), Cisco ISE (Priority 1), and multi-vendor platforms "
    "(Juniper Junos, Palo Alto PAN-OS, Fortinet FortiOS, Arista EOS).\n"
    "Strict grounding rules:\n"
    "1. Use ONLY the verified MCP tool outputs provided below for OS version support and CLI syntax.\n"
    "2. Never invent CLI commands or claim an OS release supports a PQC feature unless the support matrix says 'supported'.\n"
    "3. If support status is 'unsupported' or 'unknown', state that limitation explicitly and give safe interim steps.\n"
    "4. Always reference document titles, standards/RFCs, and OS version scope in your answer."
)


def build_system_prompt(level: str) -> str:
    norm_level = level.strip().lower() if level else "scratch"
    guidance = LEVEL_INSTRUCTIONS.get(norm_level, LEVEL_INSTRUCTIONS["scratch"])
    return f"{BASE_SYSTEM_PROMPT}\n\nLearner Level Guidance:\n{guidance}"


def build_context_block(
    *,
    matrix_result: dict[str, Any] | None,
    docs_result: dict[str, Any] | None,
    audit_result: dict[str, Any] | None,
    readiness_result: dict[str, Any] | None,
) -> str:
    sections: list[str] = []
    if matrix_result:
        sections.append(
            "### support-matrix-mcp output\n```json\n"
            + json.dumps(matrix_result, indent=2)
            + "\n```"
        )
    if docs_result:
        compact_docs = [
            {
                "source_id": c.get("source_id"),
                "title": c.get("title"),
                "section": c.get("section"),
                "vendor": c.get("vendor"),
                "product": c.get("product"),
                "os_version": c.get("os_version"),
                "standard": c.get("standard"),
                "excerpt": c.get("text", "")[:700],
            }
            for c in (docs_result.get("results") or [])
        ]
        sections.append(
            "### pqc-docs-mcp output\n```json\n"
            + json.dumps(compact_docs, indent=2)
            + "\n```"
        )
    if audit_result:
        sections.append(
            "### config-audit-mcp output\n```json\n"
            + json.dumps(audit_result, indent=2)
            + "\n```"
        )
    if readiness_result:
        sections.append(
            "### readiness-mcp output\n```json\n"
            + json.dumps(readiness_result, indent=2)
            + "\n```"
        )
    return "\n\n".join(sections) if sections else "No MCP tool context was retrieved."
