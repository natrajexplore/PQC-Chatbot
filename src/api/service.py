"""Framework-agnostic API service layer backing FastAPI endpoints and tests."""

from __future__ import annotations

from typing import Any

from src.config import Settings, get_settings
from src.orchestrator.engine import TutorOrchestrator
from src.orchestrator.mcp_client import MCPToolClient


class PQCChatbotService:
    """Provides structured handlers for /meta, /chat, /audit, and /readiness."""

    def __init__(
        self,
        *,
        settings: Settings | None = None,
        orchestrator: TutorOrchestrator | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.mcp = MCPToolClient(settings=self.settings)
        if orchestrator is not None:
            self.orchestrator = orchestrator
            self.mcp = orchestrator.mcp
        else:
            self.orchestrator = TutorOrchestrator(
                settings=self.settings,
                mcp_client=self.mcp,
            )

    def get_meta(self) -> dict[str, Any]:
        return {
            "levels": ["scratch", "intermediate", "advanced"],
            "mode": self.settings.effective_mode,
            "products": self.mcp.matrix.list_products(),
            "jev": {
                "base_url": self.settings.typesafe_base_url,
                "model": self.settings.typesafe_model,
            },
            "llm": {
                "base_url": self.settings.llm_base_url,
                "model": self.settings.llm_model,
            },
        }

    def chat(
        self,
        *,
        message: str,
        level: str = "scratch",
        vendor: str | None = None,
        product: str | None = None,
        os_version: str | None = None,
        config_snippet: str | None = None,
        show_output: str | None = None,
        history: list[dict[str, str]] | None = None,
    ) -> dict[str, Any]:
        return self.orchestrator.handle_chat(
            message,
            level=level,
            vendor=vendor,
            product=product,
            os_version=os_version,
            config_snippet=config_snippet,
            show_output=show_output,
            history=history,
        )

    def audit(
        self,
        *,
        config_text: str,
        vendor: str | None = None,
        product: str | None = None,
    ) -> dict[str, Any]:
        return self.mcp.audit_config(config_text, vendor=vendor, product=product)

    def readiness(
        self,
        *,
        cli_output: str,
        vendor: str | None = None,
        product: str | None = None,
    ) -> dict[str, Any]:
        return self.mcp.assess_readiness(cli_output, vendor=vendor, product=product)
