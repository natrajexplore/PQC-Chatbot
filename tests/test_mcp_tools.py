"""Unit tests for all four mandatory MCP tools."""

from __future__ import annotations

import unittest
from pathlib import Path

from mcp_servers.config_audit_mcp.tool import ConfigAuditTool
from mcp_servers.pqc_docs_mcp.tool import PQCDocsTool
from mcp_servers.readiness_mcp.tool import ReadinessTool
from mcp_servers.support_matrix_mcp.tool import SupportMatrixTool
from src.config import get_settings


class TestMCPTools(unittest.TestCase):
    def setUp(self) -> None:
        self.settings = get_settings(dotenv_path=Path("nonexistent.env"))
        self.docs_tool = PQCDocsTool(settings=self.settings)
        self.matrix_tool = SupportMatrixTool(settings=self.settings)
        self.audit_tool = ConfigAuditTool(settings=self.settings)
        self.readiness_tool = ReadinessTool(support_matrix=self.matrix_tool)

    def test_pqc_docs_mcp_filtered_and_empty(self) -> None:
        ise_res = self.docs_tool.search_docs("RadSec EAP-TLS", product="ise", top_k=3)
        self.assertEqual(ise_res["tool"], "pqc-docs-mcp")
        self.assertGreaterEqual(ise_res["count"], 1)
        for item in ise_res["results"]:
            self.assertEqual(item["product"], "ise")
            self.assertTrue(item["source_id"])

        empty_res = self.docs_tool.search_docs("RadSec", product="unknown-product")
        self.assertEqual(empty_res["count"], 0)
        self.assertIn("No verified documentation", empty_res["message"])

    def test_support_matrix_mcp_supported_partial_unsupported_unknown(self) -> None:
        ppk = self.matrix_tool.lookup("cisco", "ios-xe", os_version="17.12", feature="PPK")
        self.assertEqual(ppk["status"], "supported")
        self.assertTrue(ppk["last_verified"])
        self.assertTrue(ppk["source_url"])

        hybrid = self.matrix_tool.lookup("cisco", "ios-xe", os_version="17.18", feature="RFC 9370")
        self.assertEqual(hybrid["status"], "partial")

        mldsa = self.matrix_tool.lookup("cisco", "ios-xe", os_version="17.12", feature="ML-DSA")
        self.assertEqual(mldsa["status"], "unsupported")

        unknown_ver = self.matrix_tool.lookup("cisco", "ios-xe", os_version="99.9", feature="PPK")
        self.assertEqual(unknown_ver["status"], "unknown")

        unknown_vendor = self.matrix_tool.lookup("mystery", "routeros", os_version="7.0")
        self.assertEqual(unknown_vendor["status"], "unknown")

    def test_config_audit_mcp_findings_and_empty_input(self) -> None:
        legacy_cfg = """
        crypto isakmp policy 10
         encryption 3des
         hash sha1
         group 14
        ! comment line with md5 should be ignored
        crypto key generate rsa modulus 2048
        """
        res = self.audit_tool.audit(legacy_cfg, vendor="cisco", product="ios-xe")
        self.assertTrue(res["valid_input"])
        rule_ids = {f["rule_id"] for f in res["findings"]}
        self.assertIn("IOSXE-IKEV1", rule_ids)
        self.assertIn("IOSXE-WEAK-ENC", rule_ids)
        self.assertIn("IOSXE-SHA1", rule_ids)
        self.assertIn("IOSXE-WEAK-DH", rule_ids)
        self.assertIn("IOSXE-RSA-2048", rule_ids)
        self.assertNotIn("IOSXE-MD5", rule_ids)
        # Sorted critical -> high -> medium
        severities = [f["severity"] for f in res["findings"]]
        self.assertEqual(severities[0], "critical")

        empty = self.audit_tool.audit("   ", vendor="cisco", product="ios-xe")
        self.assertFalse(empty["valid_input"])
        self.assertEqual(empty["finding_count"], 0)

        prose = self.audit_tool.audit("Hello, how is the weather today?")
        self.assertFalse(prose["valid_input"])
        self.assertEqual(prose["finding_count"], 0)

    def test_readiness_mcp_complete_and_incomplete(self) -> None:
        complete = """
        Cisco IOS XE Software, Version 17.12.03
        crypto ikev2 proposal PROP1
         encryption aes-gcm-256
         prf sha384
         group 20
        RFC 8784 PPK enabled
        """
        res = self.readiness_tool.assess(complete)
        self.assertEqual(res["detected"]["vendor"], "cisco")
        self.assertEqual(res["detected"]["product"], "ios-xe")
        self.assertEqual(res["detected"]["os_version"], "17.12.03")
        self.assertEqual(res["missing_fields"], [])
        self.assertEqual(res["status"], "ready")
        self.assertGreaterEqual(res["readiness_score"], 75)
        self.assertIsNotNone(res["support_matrix"])

        incomplete = "Router# show clock\n12:00:00 UTC\n"
        inc = self.readiness_tool.assess(incomplete)
        self.assertEqual(inc["status"], "incomplete")
        self.assertIn("os_version", inc["missing_fields"])
        self.assertIn("crypto_details", inc["missing_fields"])
        self.assertTrue(inc["recommended_commands"])


if __name__ == "__main__":
    unittest.main()
