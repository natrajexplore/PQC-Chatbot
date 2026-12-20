"""MCP stdio server entrypoint for config-audit-mcp."""

from __future__ import annotations

from mcp_servers.config_audit_mcp.tool import ConfigAuditTool


def main() -> None:
    try:
        from mcp.server.fastmcp import FastMCP  # type: ignore
    except ImportError as exc:
        raise RuntimeError("Install the 'mcp' package to run config-audit-mcp over stdio.") from exc

    tool = ConfigAuditTool()
    mcp = FastMCP("config-audit-mcp")

    @mcp.tool()
    def audit_crypto_config(
        config_text: str,
        vendor: str | None = None,
        product: str | None = None,
    ) -> dict:
        """Lint pasted or generated network crypto configurations for weak algorithms and PQC gaps."""
        return tool.audit(config_text=config_text, vendor=vendor, product=product)

    mcp.run()


if __name__ == "__main__":
    main()
