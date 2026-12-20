"""Offline deterministic evaluation runner for retrieval recall@k, matrix precision, and audit rules."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from mcp_servers.config_audit_mcp.tool import ConfigAuditTool
from mcp_servers.pqc_docs_mcp.tool import PQCDocsTool
from mcp_servers.support_matrix_mcp.tool import SupportMatrixTool
from src.config import get_settings


def run_evals(dataset_path: Path | None = None) -> dict[str, Any]:
    settings = get_settings()
    ds_path = dataset_path or (Path(__file__).resolve().parent / "golden_dataset.json")
    dataset = json.loads(ds_path.read_text(encoding="utf-8"))

    docs_tool = PQCDocsTool(settings=settings)
    matrix_tool = SupportMatrixTool(settings=settings)
    audit_tool = ConfigAuditTool(settings=settings)

    failures: list[str] = []

    retrieval_hits = 0
    for case in dataset["retrieval_cases"]:
        res = docs_tool.search_docs(
            case["query"],
            top_k=case.get("top_k", 3),
            vendor=case.get("vendor"),
            product=case.get("product"),
        )
        ids = [r["source_id"] for r in res["results"]]
        if case["expected_source_id"] in ids:
            retrieval_hits += 1
        else:
            failures.append(f"{case['id']}: expected {case['expected_source_id']}, got {ids}")

    matrix_hits = 0
    for case in dataset["matrix_cases"]:
        res = matrix_tool.lookup(
            vendor=case["vendor"],
            product=case["product"],
            os_version=case.get("os_version"),
            feature=case.get("feature"),
        )
        if res["status"] == case["expected_status"]:
            matrix_hits += 1
        else:
            failures.append(
                f"{case['id']}: expected {case['expected_status']}, got {res['status']}"
            )

    audit_hits = 0
    for case in dataset["audit_cases"]:
        res = audit_tool.audit(
            case["config_text"],
            vendor=case.get("vendor"),
            product=case.get("product"),
        )
        found = sorted({f["rule_id"] for f in res["findings"]})
        expected = sorted(case["expected_rule_ids"])
        if found == expected:
            audit_hits += 1
        else:
            failures.append(f"{case['id']}: expected rules {expected}, got {found}")

    summary = {
        "retrieval_recall_at_k": f"{retrieval_hits}/{len(dataset['retrieval_cases'])}",
        "matrix_precision": f"{matrix_hits}/{len(dataset['matrix_cases'])}",
        "audit_exact_match": f"{audit_hits}/{len(dataset['audit_cases'])}",
        "failures": failures,
        "passed": len(failures) == 0,
    }
    return summary


def main() -> None:
    result = run_evals()
    print(json.dumps(result, indent=2))
    if not result["passed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
