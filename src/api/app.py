"""FastAPI application exposing /meta, /chat, /audit, and /readiness."""

from typing import Any

from src.api.service import PQCChatbotService


def create_app(service: PQCChatbotService | None = None) -> Any:
    """Create and configure the FastAPI application."""
    try:
        from fastapi import FastAPI  # type: ignore
        from fastapi.middleware.cors import CORSMiddleware  # type: ignore
        from pydantic import BaseModel, Field  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "FastAPI and Pydantic are required to start the HTTP API server. Run: pip install -e ."
        ) from exc

    svc = service or PQCChatbotService()
    app = FastAPI(title="PQC Chatbot API", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:4173",
            "http://127.0.0.1:4173",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    class ChatRequest(BaseModel):
        message: str = Field(..., min_length=1)
        level: str = "scratch"
        vendor: str | None = None
        product: str | None = None
        os_version: str | None = None
        config_snippet: str | None = None
        show_output: str | None = None
        history: list[dict[str, str]] | None = None

    class AuditRequest(BaseModel):
        config_text: str
        vendor: str | None = None
        product: str | None = None

    class ReadinessRequest(BaseModel):
        cli_output: str
        vendor: str | None = None
        product: str | None = None

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/meta")
    def meta() -> dict[str, Any]:
        return svc.get_meta()

    @app.post("/chat")
    def chat(req: ChatRequest) -> dict[str, Any]:
        return svc.chat(
            message=req.message,
            level=req.level,
            vendor=req.vendor,
            product=req.product,
            os_version=req.os_version,
            config_snippet=req.config_snippet,
            show_output=req.show_output,
            history=req.history,
        )

    @app.post("/audit")
    def audit(req: AuditRequest) -> dict[str, Any]:
        return svc.audit(
            config_text=req.config_text,
            vendor=req.vendor,
            product=req.product,
        )

    @app.post("/readiness")
    def readiness(req: ReadinessRequest) -> dict[str, Any]:
        return svc.readiness(
            cli_output=req.cli_output,
            vendor=req.vendor,
            product=req.product,
        )

    return app


app = None
try:
    app = create_app()
except RuntimeError:
    # Allows importing src.api.app in environments without FastAPI installed.
    app = None
