"""Unified MCP tool client wrapper with reliable Windows in-process execution."""

from __future__ import annotations

from typing import Any

from mcp_servers.config_audit_mcp.tool import ConfigAuditTool
from mcp_servers.pqc_docs_mcp.tool import PQCDocsTool
from mcp_servers.readiness_mcp.tool import ReadinessTool
from mcp_servers.support_matrix_mcp.tool import SupportMatrixTool
from src.config import Settings, get_settings


class MCPToolClient:
    """Dispatches calls to the four mandatory PQC MCP tools.

    Defaults to the in-process adapter for reliable Windows execution and fast testing;
    each tool also ships an MCP stdio server entrypoint under mcp_servers/*/server.py.
    """

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.docs = PQCDocsTool(settings=self.settings)
        self.matrix = SupportMatrixTool(settings=self.settings)
        self.audit = ConfigAuditTool(settings=self.settings)
        self.readiness = ReadinessTool(support_matrix=self.matrix)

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
        return self.docs.search_docs(
            query,
            top_k=top_k,
            vendor=vendor,
            product=product,
            os_version=os_version,
            level=level,
            standard=standard,
        )

    def lookup_support(
        self,
        vendor: str,
        product: str,
        os_version: str | None = None,
        feature: str | None = None,
    ) -> dict[str, Any]:
        return self.matrix.lookup(vendor=vendor, product=product, os_version=os_version, feature=feature)

    def audit_config(
        self,
        config_text: str,
        *,
        vendor: str | None = None,
        product: str | None = None,
    ) -> dict[str, Any]:
        return self.audit.audit(config_text, vendor=vendor, product=product)

    def assess_readiness(
        self,
        cli_output: str,
        *,
        vendor: str | None = None,
        product: str | None = None,
    ) -> dict[str, Any]:
        return self.readiness.assess(cli_output, vendor=vendor, product=product)
