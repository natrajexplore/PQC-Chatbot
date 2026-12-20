"""Tests for environment-driven configuration."""

from __future__ import annotations

import unittest
from pathlib import Path
from unittest import mock

from src.config import PROJECT_ROOT, get_settings


class TestConfig(unittest.TestCase):
    def test_defaults(self) -> None:
        env = {}
        with mock.patch.dict("os.environ", env, clear=True):
            settings = get_settings(dotenv_path=Path("nonexistent.env"))
        self.assertEqual(settings.llm_base_url, "http://localhost:11434/v1")
        self.assertEqual(settings.llm_model, "qwen2.5:7b-instruct")
        self.assertEqual(settings.llm_api_key, "ollama")
        self.assertEqual(settings.llm_timeout_seconds, 60.0)
        self.assertEqual(settings.data_dir, PROJECT_ROOT / "data")
        self.assertEqual(settings.index_dir, PROJECT_ROOT / "data" / "index")

    def test_overrides_and_trailing_slash_stripped(self) -> None:
        env = {
            "LLM_BASE_URL": "http://gpu-host:8000/v1/",
            "LLM_MODEL": "Qwen/Qwen2.5-14B-Instruct",
            "LLM_API_KEY": "secret-key",
            "LLM_TIMEOUT_SECONDS": "120",
            "DATA_DIR": "custom_data",
            "INDEX_DIR": "custom_index",
        }
        with mock.patch.dict("os.environ", env, clear=True):
            settings = get_settings(dotenv_path=Path("nonexistent.env"))
        self.assertEqual(settings.llm_base_url, "http://gpu-host:8000/v1")
        self.assertEqual(settings.llm_model, "Qwen/Qwen2.5-14B-Instruct")
        self.assertEqual(settings.llm_api_key, "secret-key")
        self.assertEqual(settings.llm_timeout_seconds, 120.0)
        self.assertEqual(settings.data_dir, PROJECT_ROOT / "custom_data")
        self.assertEqual(settings.index_dir, PROJECT_ROOT / "custom_index")

    def test_invalid_timeout_falls_back(self) -> None:
        with mock.patch.dict("os.environ", {"LLM_TIMEOUT_SECONDS": "-5"}, clear=True):
            settings = get_settings(dotenv_path=Path("nonexistent.env"))
        self.assertEqual(settings.llm_timeout_seconds, 60.0)


if __name__ == "__main__":
    unittest.main()
