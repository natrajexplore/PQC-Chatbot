"""Environment-driven configuration for the PQC Chatbot."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _load_dotenv(dotenv_path: Path) -> None:
    """Lightweight .env loader without requiring python-dotenv."""
    if not dotenv_path.is_file():
        return
    for raw_line in dotenv_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def _parse_float(value: str | None, default: float) -> float:
    if value is None or not value.strip():
        return default
    try:
        parsed = float(value)
    except ValueError:
        return default
    return parsed if parsed > 0 else default


@dataclass(frozen=True)
class Settings:
    """Application settings loaded from environment variables."""

    llm_base_url: str
    llm_model: str
    llm_api_key: str
    llm_timeout_seconds: float
    api_base_url: str
    data_dir: Path
    curriculum_dir: Path
    vendor_packs_dir: Path
    index_dir: Path
    typesafe_api_key: str = ""
    typesafe_base_url: str = "https://api.typesafe.ai"
    typesafe_model: str = "jev-latest"
    orchestrator_mode: str = "auto"

    @property
    def effective_mode(self) -> str:
        """Resolve 'auto' to 'jev' when TYPESAFE_API_KEY is configured, else 'llm'."""
        mode = self.orchestrator_mode.strip().lower()
        if mode in {"jev", "llm"}:
            return mode
        return "jev" if self.typesafe_api_key.strip() else "llm"


def get_settings(dotenv_path: Path | None = None) -> Settings:
    """Load settings from optional .env file and process environment."""
    _load_dotenv(dotenv_path or (PROJECT_ROOT / ".env"))

    raw_data_dir = os.environ.get("DATA_DIR", "").strip()
    data_dir = Path(raw_data_dir) if raw_data_dir else (PROJECT_ROOT / "data")
    if not data_dir.is_absolute():
        data_dir = PROJECT_ROOT / data_dir

    raw_index_dir = os.environ.get("INDEX_DIR", "").strip()
    index_dir = Path(raw_index_dir) if raw_index_dir else (data_dir / "index")
    if not index_dir.is_absolute():
        index_dir = PROJECT_ROOT / index_dir

    return Settings(
        llm_base_url=os.environ.get("LLM_BASE_URL", "http://localhost:11434/v1").rstrip("/"),
        llm_model=os.environ.get("LLM_MODEL", "qwen2.5:7b-instruct"),
        llm_api_key=os.environ.get("LLM_API_KEY", "ollama"),
        llm_timeout_seconds=_parse_float(os.environ.get("LLM_TIMEOUT_SECONDS"), 60.0),
        api_base_url=os.environ.get("API_BASE_URL", "http://localhost:8000").rstrip("/"),
        data_dir=data_dir,
        curriculum_dir=data_dir / "curriculum",
        vendor_packs_dir=data_dir / "vendor_packs",
        index_dir=index_dir,
        typesafe_api_key=os.environ.get("TYPESAFE_API_KEY", "").strip(),
        typesafe_base_url=os.environ.get("TYPESAFE_BASE_URL", "https://api.typesafe.ai").rstrip("/"),
        typesafe_model=os.environ.get("TYPESAFE_MODEL", "jev-latest").strip() or "jev-latest",
        orchestrator_mode=os.environ.get("ORCHESTRATOR_MODE", "auto").strip().lower() or "auto",
    )
