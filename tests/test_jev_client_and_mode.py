"""Unit tests for TypeSafe Jev client and Jev-only grounded orchestrator mode."""

from __future__ import annotations

import json
import unittest
from pathlib import Path
from unittest import mock

from src.config import Settings, get_settings
from src.orchestrator.engine import TutorOrchestrator
from src.orchestrator.jev_client import TypeSafeJevClient, TypeSafeJevError


class _FakeHTTPResponse:
    def __init__(self, body: dict) -> None:
        self._raw = json.dumps(body).encode("utf-8")

    def read(self) -> bytes:
        return self._raw

    def __enter__(self) -> "_FakeHTTPResponse":
        return self

    def __exit__(self, *args: object) -> None:
        return None


class _FakeJevClient:
    def __init__(self, routing: dict) -> None:
        self.routing = routing
        self.calls: list[str] = []

    def classify_query(
        self,
        message: str,
        *,
        vendor: str | None = None,
        product: str | None = None,
        os_version: str | None = None,
    ) -> dict:
        self.calls.append(message)
        return self.routing


class TestJevClientAndMode(unittest.TestCase):
    def setUp(self) -> None:
        self.settings = get_settings(dotenv_path=Path("nonexistent.env"))

    def test_effective_mode_auto_resolves_to_jev_when_key_set(self) -> None:
        with_key = Settings(
            llm_base_url="http://localhost:11434/v1",
            llm_model="qwen2.5:7b-instruct",
            llm_api_key="ollama",
            llm_timeout_seconds=10.0,
            api_base_url="http://localhost:8000",
            data_dir=self.settings.data_dir,
            curriculum_dir=self.settings.curriculum_dir,
            vendor_packs_dir=self.settings.vendor_packs_dir,
            index_dir=self.settings.index_dir,
            typesafe_api_key="ts-test-key",
            orchestrator_mode="auto",
        )
        self.assertEqual(with_key.effective_mode, "jev")

    def test_jev_client_posts_systemone_payload_and_parses_response(self) -> None:
        cfg = Settings(
            llm_base_url="http://localhost:11434/v1",
            llm_model="qwen2.5:7b-instruct",
            llm_api_key="ollama",
            llm_timeout_seconds=10.0,
            api_base_url="http://localhost:8000",
            data_dir=self.settings.data_dir,
            curriculum_dir=self.settings.curriculum_dir,
            vendor_packs_dir=self.settings.vendor_packs_dir,
            index_dir=self.settings.index_dir,
            typesafe_api_key="ts-secret",
            typesafe_base_url="https://api.typesafe.ai",
            typesafe_model="jev-latest",
        )
        client = TypeSafeJevClient(settings=cfg)
        captured: dict = {}

        def fake_urlopen(req, timeout=10.0):
            captured["url"] = req.full_url
            captured["auth"] = req.headers.get("Authorization")
            captured["body"] = json.loads(req.data.decode("utf-8"))
            return _FakeHTTPResponse(
                {
                    "answers": {
                        "intent": {"choice": "support_matrix"},
                        "feature": {"choice": "PPK"},
                        "needs_config_guidance": {"value": True},
                    }
                }
            )

        with mock.patch("urllib.request.urlopen", side_effect=fake_urlopen):
            res = client.classify_query("Does IOS-XE 17.12 support PPK?", vendor="cisco", product="ios-xe", os_version="17.12")

        self.assertEqual(captured["url"], "https://api.typesafe.ai/v1/systemone")
        self.assertEqual(captured["auth"], "Bearer ts-secret")
        self.assertEqual(captured["body"]["model"], "jev-latest")
        self.assertEqual(res["intent"], "support_matrix")
        self.assertEqual(res["feature_hint"], "PPK")
        self.assertTrue(res["needs_config_guidance"])

    def test_orchestrator_jev_only_grounded_response_with_citations(self) -> None:
        fake_jev = _FakeJevClient(
            {
                "intent": "support_matrix",
                "feature_hint": "PPK",
                "needs_config_guidance": True,
                "model": "jev-latest",
            }
        )
        orch = TutorOrchestrator(settings=self.settings, jev_client=fake_jev)  # type: ignore[arg-type]
        resp = orch.handle_chat(
            "Check RFC 8784 PPK on Cisco IOS-XE",
            level="advanced",
            vendor="cisco",
            product="ios-xe",
            os_version="17.12",
        )
        self.assertEqual(resp["mode"], "jev")
        self.assertIn("typesafe-jev", resp["tool_trace"])
        self.assertIn("support-matrix-mcp", resp["tool_trace"])
        self.assertIn("pqc-docs-mcp", resp["tool_trace"])
        self.assertIn("Support Matrix Verdict", resp["answer"])
        self.assertIn("Verified Documentation", resp["answer"])
        self.assertTrue(resp["citations"])
        self.assertIsNone(resp["llm_error"])
        self.assertIsNone(resp["jev_error"])

    def test_orchestrator_jev_error_falls_back_gracefully(self) -> None:
        orch = TutorOrchestrator(
            settings=Settings(
                llm_base_url="http://localhost:11434/v1",
                llm_model="qwen2.5:7b-instruct",
                llm_api_key="ollama",
                llm_timeout_seconds=1.0,
                api_base_url="http://localhost:8000",
                data_dir=self.settings.data_dir,
                curriculum_dir=self.settings.curriculum_dir,
                vendor_packs_dir=self.settings.vendor_packs_dir,
                index_dir=self.settings.index_dir,
                typesafe_api_key="ts-key",
                orchestrator_mode="jev",
            )
        )
        with mock.patch.object(orch.jev, "classify_query", side_effect=TypeSafeJevError("timeout")):
            resp = orch.handle_chat("What is CBOM?", level="scratch")
        self.assertEqual(resp["mode"], "jev")
        self.assertEqual(resp["jev_error"], "timeout")
        self.assertIn("pqc-docs-mcp", resp["tool_trace"])
        self.assertIn("Verified Documentation", resp["answer"])
        self.assertTrue(resp["citations"])


if __name__ == "__main__":
    unittest.main()
