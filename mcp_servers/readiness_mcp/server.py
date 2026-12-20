"""MCP stdio server entrypoint for readiness-mcp."""

from __future__ import annotations

from mcp_servers.readiness_mcp.tool import ReadinessTool


def main() -> None:
    try:
        from mcp.server.fastmcp import FastMCP  # type: ignore
    except ImportError as exc:
        raise RuntimeError("Install the 'mcp' package to run readiness-mcp over stdio.") from exc

    tool = ReadinessTool()
    mcp = FastMCP("readiness-mcp")

    @mcp.tool()
    def assess_pqc_readiness(
        cli_output: str,
        vendor: str | None = None,
        product: str | None = None,
    ) -> dict:
        """Parse pasted show version / show crypto CLI outputs into a PQC readiness scorecard."""
        return tool.assess(cli_output=cli_output, vendor=vendor, product=product)

    mcp.run()


if __name__ == "__main__":
    main()
