"""Filtered hybrid PQC documentation search tool."""

from __future__ import annotations

from typing import Any

from src.config import Settings, get_settings
from src.rag.retriever import HybridRetriever


class PQCDocsTool:
    """In-process and MCP-exposed filtered hybrid documentation search."""

    def __init__(self, settings: Settings | None = None, retriever: HybridRetriever | None = None) -> None:
        self.settings = settings or get_settings()
        self.retriever = retriever or HybridRetriever.build_or_load(
            self.settings.curriculum_dir,
            self.settings.vendor_packs_dir,
            self.settings.index_dir,
        )

    def search_docs(
        self,
        query: str,
        *,
        top_k: int = 5,
        vendor: str | None = None,
        product: str | None = None,
        os_version: str | None = None,
        level: str | None = None,
        standard: str | None = None,
    ) -> dict[str, Any]:
        results = self.retriever.search(
            query,
            top_k=top_k,
            vendor=vendor,
            product=product,
            os_version=os_version,
            level=level,
            standard=standard,
        )
        return {
            "tool": "pqc-docs-mcp",
            "query": query,
            "filters": {
                "vendor": vendor,
                "product": product,
                "os_version": os_version,
                "level": level,
                "standard": standard,
            },
            "count": len(results),
            "results": results,
            "message": (
                ""
                if results
                else "No verified documentation matched the provided query and metadata filters."
            ),
        }
