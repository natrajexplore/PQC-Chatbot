"""Unit tests for curriculum metadata, vendor pack YAML schemas, and hybrid RAG."""

from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path

from src.config import get_settings
from src.rag.loader import REQUIRED_FRONT_MATTER_KEYS, load_all_chunks, parse_front_matter
from src.rag.retriever import HybridRetriever
from src.yaml_utils import load_yaml_file


class TestKnowledgeAndRAG(unittest.TestCase):
    def setUp(self) -> None:
        self.settings = get_settings(dotenv_path=Path("nonexistent.env"))

    def test_curriculum_front_matter_complete(self) -> None:
        files = sorted(self.settings.curriculum_dir.rglob("*.md"))
        self.assertGreaterEqual(len(files), 3)
        for md_file in files:
            meta, body = parse_front_matter(md_file.read_text(encoding="utf-8"))
            for key in REQUIRED_FRONT_MATTER_KEYS:
                self.assertTrue(meta.get(key), f"{md_file} missing {key}")
            self.assertTrue(body.strip(), f"{md_file} has empty body")

    def test_vendor_pack_yaml_schemas(self) -> None:
        matrices = sorted(self.settings.vendor_packs_dir.rglob("support_matrix.yaml"))
        rules_files = sorted(self.settings.vendor_packs_dir.rglob("audit_rules.yaml"))
        self.assertGreaterEqual(len(matrices), 6)  # ios-xe, ise + 4 multi-vendor
        self.assertGreaterEqual(len(rules_files), 6)

        for path in matrices:
            data = load_yaml_file(path)
            self.assertIsInstance(data, dict, str(path))
            for key in ("vendor", "product", "last_verified", "source_url", "entries"):
                self.assertIn(key, data, f"{path} missing {key}")
            self.assertIsInstance(data["entries"], list)
            for entry in data["entries"]:
                self.assertIn("feature", entry)
                self.assertIn("status", entry)
                self.assertIn(entry["status"], {"supported", "partial", "unsupported"})

        for path in rules_files:
            data = load_yaml_file(path)
            self.assertIsInstance(data, dict, str(path))
            self.assertIn("vendor", data)
            self.assertIn("product", data)
            self.assertIsInstance(data.get("rules"), list)
            for rule in data["rules"]:
                for key in ("id", "severity", "pattern", "message", "remediation"):
                    self.assertTrue(rule.get(key), f"{path} rule missing {key}")

    def test_hybrid_search_exact_cli_and_rfc(self) -> None:
        chunks = load_all_chunks(self.settings.curriculum_dir, self.settings.vendor_packs_dir)
        retriever = HybridRetriever(chunks)
        results = retriever.search("crypto ikev2 proposal RFC 8784 PPK", top_k=3)
        self.assertTrue(results)
        self.assertEqual(results[0]["product"], "ios-xe")
        self.assertIn("8784", results[0]["standard"])

    def test_hybrid_search_conceptual_beginner_query(self) -> None:
        chunks = load_all_chunks(self.settings.curriculum_dir, self.settings.vendor_packs_dir)
        retriever = HybridRetriever(chunks)
        results = retriever.search("what is harvest now decrypt later", top_k=3)
        self.assertTrue(results)
        self.assertEqual(results[0]["level"], "scratch")

    def test_metadata_filtering_and_empty_result(self) -> None:
        chunks = load_all_chunks(self.settings.curriculum_dir, self.settings.vendor_packs_dir)
        retriever = HybridRetriever(chunks)
        scoped = retriever.search(
            "PPK IKEv2",
            top_k=5,
            vendor="cisco",
            product="ios-xe",
            level="advanced",
        )
        self.assertTrue(scoped)
        for item in scoped:
            self.assertEqual(item["vendor"], "cisco")
            self.assertEqual(item["product"], "ios-xe")
            self.assertEqual(item["level"], "advanced")
            self.assertTrue(item["source_id"])
            self.assertTrue(item["title"])
            self.assertTrue(item["os_version"])

        empty = retriever.search("PPK", vendor="nonexistent", product="ghost-os")
        self.assertEqual(empty, [])

    def test_pluggable_vendor_pack_reindex(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            packs_dir = tmp_path / "vendor_packs"
            index_dir = tmp_path / "index"
            shutil.copytree(self.settings.vendor_packs_dir, packs_dir)

            new_doc = packs_dir / "multi_vendor" / "acme_os" / "docs" / "acme.md"
            new_doc.parent.mkdir(parents=True, exist_ok=True)
            new_doc.write_text(
                "---\n"
                "title: AcmeOS Quantum Tunnel Guide\n"
                "level: advanced\n"
                "standard: RFC 9370\n"
                "source_id: acme-os-pqc-01\n"
                "vendor: acme\n"
                "product: acme-os\n"
                "os_version: \"9.1\"\n"
                "---\n\n"
                "# AcmeOS\n\nConfigure acme-mlkem-hybrid tunnel mode.\n",
                encoding="utf-8",
            )
            retriever = HybridRetriever.build_or_load(
                self.settings.curriculum_dir,
                packs_dir,
                index_dir,
                rebuild=True,
            )
            hits = retriever.search("acme-mlkem-hybrid", vendor="acme", product="acme-os")
            self.assertEqual(len(hits), 1)
            self.assertEqual(hits[0]["source_id"], "acme-os-pqc-01")


if __name__ == "__main__":
    unittest.main()
