"""Unit and integration tests for LLM client, adaptive tutor orchestrator, and API service."""

from __future__ import annotations

import unittest
from pathlib import Path
from unittest import mock

from src.api.service import PQCChatbotService
from src.config import Settings, get_settings
from src.orchestrator.engine import TutorOrchestrator
from src.orchestrator.llm_client import LLMBackendError, OpenAICompatibleLLMClient
from src.orchestrator.prompts import build_system_prompt


class _FakeLLMClient:
    def __init__(self, reply: str) -> None:
        self.reply = reply
        self.last_messages: list[dict[str, str]] = []

    def chat(self, messages: list[dict[str, str]], *, temperature: float = 0.2, max_tokens: int = 1200) -> str:
        self.last_messages = messages
        return self.reply


class TestOrchestratorAndAPI(unittest.TestCase):
    def setUp(self) -> None:
        self.settings = get_settings(dotenv_path=Path("nonexistent.env"))

    def test_prompt_adapts_to_level(self) -> None:
        scratch = build_system_prompt("scratch")
        intermediate = build_system_prompt("intermediate")
        advanced = build_system_prompt("advanced")
        self.assertIn("SCRATCH", scratch)
        self.assertIn("INTERMEDIATE", intermediate)
        self.assertIn("ADVANCED", advanced)

    def test_llm_client_unreachable_raises_clean_error(self) -> None:
        bad_settings = Settings(
            llm_base_url="http://127.0.0.1:1/v1",
            llm_model="test-model",
            llm_api_key="test-key",
            llm_timeout_seconds=1.0,
            api_base_url="http://localhost:8000",
            data_dir=self.settings.data_dir,
            curriculum_dir=self.settings.curriculum_dir,
            vendor_packs_dir=self.settings.vendor_packs_dir,
            index_dir=self.settings.index_dir,
        )
        client = OpenAICompatibleLLMClient(settings=bad_settings)
        with self.assertRaises(LLMBackendError) as ctx:
            client.chat([{"role": "user", "content": "hi"}])
        self.assertIn("127.0.0.1:1", str(ctx.exception))

    def test_orchestrator_runs_mandatory_mcp_tools_and_citations(self) -> None:
        fake_llm = _FakeLLMClient(
            "Use AES-256-GCM and SHA-384:\n```ios\ncrypto ikev2 proposal PROP\n encryption aes-gcm-256\n```"
        )
        orch = TutorOrchestrator(settings=self.settings, llm_client=fake_llm)  # type: ignore[arg-type]
        resp = orch.handle_chat(
            "Configure IKEv2 PPK on Cisco IOS-XE",
            level="advanced",
            vendor="cisco",
            product="ios-xe",
            os_version="17.12",
        )
        self.assertIn("support-matrix-mcp", resp["tool_trace"])
        self.assertIn("pqc-docs-mcp", resp["tool_trace"])
        self.assertIn("config-audit-mcp", resp["tool_trace"])
        self.assertTrue(resp["citations"])
        self.assertEqual(resp["citations"][0]["product"], "ios-xe")
        self.assertIsNone(resp["llm_error"])

    def test_orchestrator_unsupported_version_guardrail(self) -> None:
        fake_llm = _FakeLLMClient("Here is how you might configure it.")
        orch = TutorOrchestrator(settings=self.settings, llm_client=fake_llm)  # type: ignore[arg-type]
        resp = orch.handle_chat(
            "Configure ML-DSA certificates on IOS-XE",
            level="advanced",
            vendor="cisco",
            product="ios-xe",
            os_version="17.12",
        )
        self.assertEqual(resp["support_matrix"]["status"], "unsupported")
        self.assertTrue(resp["guardrail_warnings"])
        self.assertIn("Guardrail:", resp["answer"])

        unknown_resp = orch.handle_chat(
            "Configure PPK on IOS-XE",
            level="advanced",
            vendor="cisco",
            product="ios-xe",
            os_version="99.1",
        )
        self.assertEqual(unknown_resp["support_matrix"]["status"], "unknown")
        self.assertTrue(unknown_resp["guardrail_warnings"])
        self.assertIn("Guardrail:", unknown_resp["answer"])

    def test_orchestrator_handles_llm_backend_error_gracefully(self) -> None:
        orch = TutorOrchestrator(settings=self.settings)
        with mock.patch.object(orch.llm, "chat", side_effect=LLMBackendError("connection refused")):
            resp = orch.handle_chat("What is HNDL?", level="scratch")
        self.assertIn("unreachable", resp["answer"].lower())
        self.assertEqual(resp["llm_error"], "connection refused")
        self.assertIn("pqc-docs-mcp", resp["tool_trace"])

    def test_service_meta_audit_readiness_chat(self) -> None:
        fake_llm = _FakeLLMClient("HNDL means Harvest Now, Decrypt Later.")
        orch = TutorOrchestrator(settings=self.settings, llm_client=fake_llm)  # type: ignore[arg-type]
        svc = PQCChatbotService(settings=self.settings, orchestrator=orch)

        meta = svc.get_meta()
        self.assertEqual(meta["levels"], ["scratch", "intermediate", "advanced"])
        self.assertGreaterEqual(len(meta["products"]), 6)

        audit = svc.audit(
            config_text="crypto ikev2 proposal X\n integrity sha1\n",
            vendor="cisco",
            product="ios-xe",
        )
        self.assertGreaterEqual(audit["finding_count"], 1)

        readiness = svc.readiness(cli_output="Cisco IOS XE Software, Version 17.12.01\ngroup 20\n")
        self.assertEqual(readiness["detected"]["os_version"], "17.12.01")

        chat = svc.chat(message="Explain HNDL", level="scratch")
        self.assertIn("HNDL", chat["answer"])


if __name__ == "__main__":
    unittest.main()
