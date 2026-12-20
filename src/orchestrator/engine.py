"""Adaptive tutor orchestrator enforcing mandatory MCP checks and citation guardrails."""

from __future__ import annotations

import re
from typing import Any

from src.config import Settings, get_settings
from src.orchestrator.llm_client import LLMBackendError, OpenAICompatibleLLMClient
from src.orchestrator.mcp_client import MCPToolClient
from src.orchestrator.prompts import build_context_block, build_system_prompt


_CODE_BLOCK_RE = re.compile(r"```(?:[a-zA-Z0-9_-]+)?\n(.*?)```", re.DOTALL)
_CONFIG_INTENT_RE = re.compile(
    r"\b(configure|config|cli|proposal|ikev2|ppk|ipsec|radsec|tls|cipher|hardening|migrate|audit)\b",
    re.IGNORECASE,
)
_FEATURE_HINTS = (
    ("ml-dsa", "ML-DSA"),
    ("mldsa", "ML-DSA"),
    ("rfc 9370", "RFC 9370"),
    ("ml-kem", "ML-KEM"),
    ("rfc 8784", "PPK"),
    ("ppk", "PPK"),
    ("radsec", "RadSec"),
    ("tls 1.3", "TLS 1.3"),
    ("macsec", "MACsec"),
)


def _detect_feature_hint(message: str) -> str | None:
    lowered = message.lower()
    for needle, feature in _FEATURE_HINTS:
        if needle in lowered:
            return feature
    return None


def _extract_citations(docs_result: dict[str, Any] | None) -> list[dict[str, str]]:
    if not docs_result:
        return []
    seen: set[str] = set()
    citations: list[dict[str, str]] = []
    for item in docs_result.get("results") or []:
        source_id = str(item.get("source_id", ""))
        if not source_id or source_id in seen:
            continue
        seen.add(source_id)
        citations.append(
            {
                "source_id": source_id,
                "title": str(item.get("title", "")),
                "section": str(item.get("section", "")),
                "standard": str(item.get("standard", "")),
                "vendor": str(item.get("vendor", "")),
                "product": str(item.get("product", "")),
                "os_version": str(item.get("os_version", "")),
            }
        )
    return citations


class TutorOrchestrator:
    """Coordinates hybrid RAG, MCP verification, LLM inference, and version guardrails."""

    def __init__(
        self,
        *,
        settings: Settings | None = None,
        mcp_client: MCPToolClient | None = None,
        llm_client: OpenAICompatibleLLMClient | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.mcp = mcp_client or MCPToolClient(settings=self.settings)
        self.llm = llm_client or OpenAICompatibleLLMClient(settings=self.settings)

    def handle_chat(
        self,
        message: str,
        *,
        level: str = "scratch",
        vendor: str | None = None,
        product: str | None = None,
        os_version: str | None = None,
        config_snippet: str | None = None,
        show_output: str | None = None,
        history: list[dict[str, str]] | None = None,
    ) -> dict[str, Any]:
        tool_trace: list[str] = []
        matrix_result: dict[str, Any] | None = None
        docs_result: dict[str, Any] | None = None
        audit_result: dict[str, Any] | None = None
        readiness_result: dict[str, Any] | None = None
        guardrail_warnings: list[str] = []

        norm_level = level.strip().lower() if level else "scratch"
        norm_vendor = vendor.strip().lower() if vendor and vendor.strip().lower() != "all" else None
        norm_product = product.strip().lower() if product and product.strip().lower() != "all" else None

        # 1. Mandatory support-matrix-mcp pre-flight when scoped to a vendor/product
        if norm_vendor and norm_product:
            feature_hint = _detect_feature_hint(message)
            matrix_result = self.mcp.lookup_support(
                vendor=norm_vendor,
                product=norm_product,
                os_version=os_version,
                feature=feature_hint,
            )
            tool_trace.append("support-matrix-mcp")
            if matrix_result.get("status") in {"unsupported", "unknown"}:
                guardrail_warnings.append(
                    f"Support matrix reports '{matrix_result['status']}' for {norm_vendor} {norm_product} "
                    f"{os_version or ''}. Do not treat unverified CLI syntax as shipping support.".strip()
                )

        # 2. Mandatory pqc-docs-mcp hybrid RAG lookup
        docs_result = self.mcp.search_docs(
            message,
            top_k=4,
            vendor=norm_vendor,
            product=norm_product,
            os_version=os_version,
            level=norm_level if not (norm_vendor and norm_product) else None,
        )
        # If strict vendor/level filter returned nothing, fall back to unfiltered docs search
        if docs_result["count"] == 0 and (norm_vendor or norm_product or os_version):
            docs_result = self.mcp.search_docs(message, top_k=4)
        tool_trace.append("pqc-docs-mcp")

        # 3. Optional pasted config audit pre-flight
        if config_snippet and config_snippet.strip():
            audit_result = self.mcp.audit_config(
                config_snippet,
                vendor=norm_vendor,
                product=norm_product,
            )
            tool_trace.append("config-audit-mcp")

        # 4. Optional pasted show output readiness pre-flight
        if show_output and show_output.strip():
            readiness_result = self.mcp.assess_readiness(
                show_output,
                vendor=norm_vendor,
                product=norm_product,
            )
            tool_trace.append("readiness-mcp")

        system_prompt = build_system_prompt(norm_level)
        context_block = build_context_block(
            matrix_result=matrix_result,
            docs_result=docs_result,
            audit_result=audit_result,
            readiness_result=readiness_result,
        )

        messages: list[dict[str, str]] = [
            {"role": "system", "content": f"{system_prompt}\n\nVerified Context:\n{context_block}"}
        ]
        if history:
            messages.extend(history[-6:])
        messages.append({"role": "user", "content": message})

        llm_error: str | None = None
        try:
            answer = self.llm.chat(messages)
        except LLMBackendError as exc:
            llm_error = str(exc)
            answer = (
                "The configured LLM backend is currently unreachable, so here is the verified "
                "MCP context collected for your question.\n\n"
                f"Error: {llm_error}"
            )

        # 5. Post-generation guardrail: lint any code blocks returned for config requests
        if _CONFIG_INTENT_RE.search(message) or _CODE_BLOCK_RE.search(answer):
            code_blocks = _CODE_BLOCK_RE.findall(answer)
            if code_blocks and "config-audit-mcp" not in tool_trace:
                combined_code = "\n".join(code_blocks)
                audit_result = self.mcp.audit_config(
                    combined_code,
                    vendor=norm_vendor,
                    product=norm_product,
                )
                tool_trace.append("config-audit-mcp")
                if audit_result.get("finding_count", 0) > 0:
                    guardrail_warnings.append(
                        f"Generated config snippet triggered {audit_result['finding_count']} audit finding(s); review before use."
                    )

        if guardrail_warnings and matrix_result and matrix_result.get("status") in {"unsupported", "unknown"}:
            warning_banner = "\n".join(f"> Guardrail: {w}" for w in guardrail_warnings)
            if "unsupported" not in answer.lower() and "unknown" not in answer.lower():
                answer = f"{warning_banner}\n\n{answer}"

        return {
            "answer": answer,
            "level": norm_level,
            "scope": {
                "vendor": norm_vendor,
                "product": norm_product,
                "os_version": os_version,
            },
            "tool_trace": tool_trace,
            "citations": _extract_citations(docs_result),
            "support_matrix": matrix_result,
            "audit": audit_result,
            "readiness": readiness_result,
            "guardrail_warnings": guardrail_warnings,
            "llm_error": llm_error,
        }
