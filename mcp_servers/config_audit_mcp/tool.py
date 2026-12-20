"""YAML-driven static crypto configuration linter for multi-vendor network devices."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from src.config import Settings, get_settings
from src.yaml_utils import load_yaml_file


SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}

_CONFIG_HINT_RE = re.compile(
    r"\b(crypto|ikev[12]|isakmp|ipsec|transform-set|group|dh-group|dhgrp|"
    r"encryption|integrity|prf|hash|modulus|tls|ssl|radius|radsec|pap|"
    r"framed-mtu|macsec|gcm-aes|sha-?1|md5|3des|des|proposal|policy|set)\b",
    re.IGNORECASE,
)


class ConfigAuditTool:
    """Evaluates YAML-defined static lint rules against pasted/generated configs."""

    def __init__(self, settings: Settings | None = None, vendor_packs_dir: Path | None = None) -> None:
        self.settings = settings or get_settings()
        self.vendor_packs_dir = vendor_packs_dir or self.settings.vendor_packs_dir
        self._rule_sets: dict[tuple[str, str], list[dict[str, Any]]] = {}
        self.reload()

    def reload(self) -> None:
        self._rule_sets.clear()
        if not self.vendor_packs_dir.is_dir():
            return
        for path in sorted(self.vendor_packs_dir.rglob("audit_rules.yaml")):
            data = load_yaml_file(path)
            if not isinstance(data, dict):
                continue
            vendor = str(data.get("vendor", "")).lower()
            product = str(data.get("product", "")).lower()
            rules = data.get("rules") or []
            compiled_rules: list[dict[str, Any]] = []
            for rule in rules:
                if not isinstance(rule, dict) or not rule.get("pattern"):
                    continue
                compiled_rules.append(
                    {
                        "id": str(rule.get("id", "RULE")),
                        "severity": str(rule.get("severity", "medium")).lower(),
                        "regex": re.compile(str(rule["pattern"]), re.IGNORECASE),
                        "message": str(rule.get("message", "")),
                        "remediation": str(rule.get("remediation", "")),
                        "vendor": vendor,
                        "product": product,
                    }
                )
            if vendor and product:
                self._rule_sets[(vendor, product)] = compiled_rules

    def _select_rules(self, vendor: str | None, product: str | None) -> list[dict[str, Any]]:
        v = vendor.strip().lower() if vendor and vendor.strip().lower() != "all" else None
        p = product.strip().lower() if product and product.strip().lower() != "all" else None
        selected: list[dict[str, Any]] = []
        for (rv, rp), rules in self._rule_sets.items():
            if v and rv != v:
                continue
            if p and rp != p:
                continue
            selected.extend(rules)
        return selected

    def audit(
        self,
        config_text: str,
        *,
        vendor: str | None = None,
        product: str | None = None,
    ) -> dict[str, Any]:
        if not config_text or not config_text.strip():
            return {
                "tool": "config-audit-mcp",
                "valid_input": False,
                "vendor": vendor,
                "product": product,
                "finding_count": 0,
                "findings": [],
                "message": "Configuration input is empty. Paste a device config snippet to audit.",
            }

        if not _CONFIG_HINT_RE.search(config_text):
            return {
                "tool": "config-audit-mcp",
                "valid_input": False,
                "vendor": vendor,
                "product": product,
                "finding_count": 0,
                "findings": [],
                "message": (
                    "Input does not appear to contain network cryptographic configuration syntax. "
                    "No findings were generated."
                ),
            }

        rules = self._select_rules(vendor, product)
        findings: list[dict[str, Any]] = []
        seen: set[tuple[str, int]] = set()

        for line_no, raw_line in enumerate(config_text.splitlines(), start=1):
            stripped = raw_line.strip()
            if not stripped or stripped.startswith(("!", "#")):
                continue
            for rule in rules:
                if rule["regex"].search(stripped):
                    dedupe_key = (rule["id"], line_no)
                    if dedupe_key in seen:
                        continue
                    seen.add(dedupe_key)
                    findings.append(
                        {
                            "rule_id": rule["id"],
                            "severity": rule["severity"],
                            "vendor": rule["vendor"],
                            "product": rule["product"],
                            "line_number": line_no,
                            "matched_line": stripped,
                            "message": rule["message"],
                            "remediation": rule["remediation"],
                        }
                    )

        findings.sort(
            key=lambda item: (SEVERITY_ORDER.get(item["severity"], 99), item["line_number"], item["rule_id"])
        )

        return {
            "tool": "config-audit-mcp",
            "valid_input": True,
            "vendor": vendor,
            "product": product,
            "finding_count": len(findings),
            "findings": findings,
            "summary": _summarize_findings(findings),
            "message": (
                "No deprecated cryptographic patterns matched the active rules."
                if not findings
                else f"Detected {len(findings)} finding(s) requiring review."
            ),
        }


def _summarize_findings(findings: list[dict[str, Any]]) -> dict[str, int]:
    counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    for item in findings:
        sev = item["severity"]
        if sev in counts:
            counts[sev] += 1
    return counts
