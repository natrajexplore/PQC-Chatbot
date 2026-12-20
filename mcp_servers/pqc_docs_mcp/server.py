"""MCP stdio server entrypoint for pqc-docs-mcp."""

from __future__ import annotations

from mcp_servers.pqc_docs_mcp.tool import PQCDocsTool


def main() -> None:
    try:
        from mcp.server.fastmcp import FastMCP  # type: ignore
    except ImportError as exc:
        raise RuntimeError("Install the 'mcp' package to run pqc-docs-mcp over stdio.") from exc

    tool = PQCDocsTool()
    mcp = FastMCP("pqc-docs-mcp")

    @mcp.tool()
    def search_pqc_docs(
        query: str,
        top_k: int = 5,
        vendor: str | None = None,
        product: str | None = None,
        os_version: str | None = None,
        level: str | None = None,
        standard: str | None = None,
    ) -> dict:
        """Search curated PQC standards and vendor documentation with metadata filters."""
        return tool.search_docs(
            query,
            top_k=top_k,
            vendor=vendor,
            product=product,
            os_version=os_version,
            level=level,
            standard=standard,
        )

    mcp.run()


if __name__ == "__main__":
    main()
