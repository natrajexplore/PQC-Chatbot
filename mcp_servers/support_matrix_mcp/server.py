"""MCP stdio server entrypoint for support-matrix-mcp."""

from __future__ import annotations

from mcp_servers.support_matrix_mcp.tool import SupportMatrixTool


def main() -> None:
    try:
        from mcp.server.fastmcp import FastMCP  # type: ignore
    except ImportError as exc:
        raise RuntimeError("Install the 'mcp' package to run support-matrix-mcp over stdio.") from exc

    tool = SupportMatrixTool()
    mcp = FastMCP("support-matrix-mcp")

    @mcp.tool()
    def lookup_pqc_support(
        vendor: str,
        product: str,
        os_version: str | None = None,
        feature: str | None = None,
    ) -> dict:
        """Look up curated OS release support status for PQC features and standards."""
        return tool.lookup(vendor=vendor, product=product, os_version=os_version, feature=feature)

    mcp.run()


if __name__ == "__main__":
    main()
