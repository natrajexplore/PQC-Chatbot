"""Pasted read-only device output parser for PQC & CNSA 2.0 readiness scoring."""

from __future__ import annotations

import re
from typing import Any

from mcp_servers.support_matrix_mcp.tool import SupportMatrixTool


_IOSXE_VER_RE = re.compile(r"Cisco IOS XE Software,\s*Version\s+([0-9]+\.[0-9]+(?:\.[0-9a-zA-Z]+)*)", re.IGNORECASE)
_ISE_VER_RE = re.compile(r"Cisco Identity Services Engine.*?Version\s*[:\s]+([0-9]+\.[0-9]+(?:\.[0-9]+)*)", re.IGNORECASE)
_GENERIC_VER_RE = re.compile(r"\b(?:JUNOS|PAN-OS|FortiOS|EOS)\s*(?:version|release|v)?\s*[:\s]*([0-9]+\.[0-9]+(?:\.[0-9a-zA-Z-]+)*)", re.IGNORECASE)
_CRYPTO_DETAIL_RE = re.compile(
    r"\b(ikev2|ipsec|aes-gcm|aes-cbc|sha-?(?:1|256|384|512)|dh\s*group|group\s*\d+|"
    r"rsa|ecdsa|tls\s*1\.[0-3]|radsec|ppk|macsec|cipher|encryption)\b",
    re.IGNORECASE,
)


class ReadinessTool:
    """Parses pasted `show version` / `show crypto` CLI outputs into a readiness scorecard."""

    def __init__(self, support_matrix: SupportMatrixTool | None = None) -> None:
        self.support_matrix = support_matrix or SupportMatrixTool()

    def assess(
        self,
        cli_output: str,
        *,
        vendor: str | None = None,
        product: str | None = None,
    ) -> dict[str, Any]:
        if not cli_output or not cli_output.strip():
            return {
                "tool": "readiness-mcp",
                "detected": {"vendor": vendor, "product": product, "os_version": None},
                "readiness_score": 0,
                "status": "incomplete",
                "missing_fields": ["os_version", "crypto_details"],
                "support_matrix": None,
                "recommended_commands": [
                    "show version",
                    "show crypto ikev2 proposal",
                    "show crypto ikev2 sa detailed",
                    "show crypto ipsec sa",
                ],
                "next_steps": ["Paste read-only `show version` and crypto summary outputs to score readiness."],
            }

        det_vendor = vendor.strip().lower() if vendor and vendor.strip().lower() != "all" else None
        det_product = product.strip().lower() if product and product.strip().lower() != "all" else None
        det_version: str | None = None

        if match := _IOSXE_VER_RE.search(cli_output):
            det_vendor = det_vendor or "cisco"
            det_product = det_product or "ios-xe"
            det_version = match.group(1)
        elif match := _ISE_VER_RE.search(cli_output):
            det_vendor = det_vendor or "cisco"
            det_product = det_product or "ise"
            det_version = match.group(1)
        elif match := _GENERIC_VER_RE.search(cli_output):
            det_version = match.group(1)
            lowered = cli_output.lower()
            if "junos" in lowered:
                det_vendor = det_vendor or "juniper"
                det_product = det_product or "junos"
            elif "pan-os" in lowered:
                det_vendor = det_vendor or "paloalto"
                det_product = det_product or "pan-os"
            elif "fortios" in lowered:
                det_vendor = det_vendor or "fortinet"
                det_product = det_product or "fortios"
            elif "eos" in lowered:
                det_vendor = det_vendor or "arista"
                det_product = det_product or "eos"

        crypto_matches = sorted({m.group(0).lower() for m in _CRYPTO_DETAIL_RE.finditer(cli_output)})
        missing_fields: list[str] = []
        if not det_version:
            missing_fields.append("os_version")
        if not crypto_matches:
            missing_fields.append("crypto_details")

        matrix_result = None
        if det_vendor and det_product:
            matrix_result = self.support_matrix.lookup(det_vendor, det_product, os_version=det_version)

        score = 0
        next_steps: list[str] = []
        lowered_output = cli_output.lower()

        if det_version:
            score += 20
        if "aes-gcm-256" in lowered_output or "aes256gcm" in lowered_output or "aes-256-gcm" in lowered_output:
            score += 25
        elif "aes-cbc-256" in lowered_output or "aes-256" in lowered_output:
            score += 15
            next_steps.append("Prefer AES-256-GCM over AES-CBC-256 where supported.")
        if "sha384" in lowered_output or "sha-384" in lowered_output or "sha512" in lowered_output:
            score += 15
        if re.search(r"\b(group\s*(20|21)|dhgrp\s*(20|21)|ecp-?384|ecp-?521)\b", lowered_output):
            score += 20
        if "ppk" in lowered_output or "rfc 8784" in lowered_output:
            score += 20
        elif "tls 1.3" in lowered_output or "radsec" in lowered_output:
            score += 15

        if re.search(r"\b(sha1|sha-1|md5|3des|des|ikev1)\b", lowered_output):
            score = max(0, score - 25)
            next_steps.append("Eliminate legacy SHA-1, MD5, 3DES, DES, or IKEv1 settings immediately.")

        score = min(100, score)

        if matrix_result:
            if matrix_result["status"] in {"supported", "partial"}:
                next_steps.append(
                    f"Review {det_vendor} {det_product} {det_version or ''} entries in support matrix "
                    f"(overall status: {matrix_result['status']}).".strip()
                )
            elif matrix_result["status"] == "unknown":
                next_steps.append("OS version is not verified in the curated support matrix; check release notes.")

        recommended_commands: list[str] = []
        if missing_fields:
            if det_product == "ise":
                recommended_commands = [
                    "show version",
                    "show application version ise",
                ]
            else:
                recommended_commands = [
                    "show version",
                    "show crypto ikev2 proposal",
                    "show crypto ikev2 sa detailed",
                    "show crypto ipsec sa",
                    "show crypto pki certificates",
                ]
            next_steps.append(
                f"Incomplete output (missing: {', '.join(missing_fields)}). Run the listed read-only commands."
            )

        status = "incomplete" if missing_fields else ("ready" if score >= 75 else "needs-hardening")
        return {
            "tool": "readiness-mcp",
            "detected": {
                "vendor": det_vendor,
                "product": det_product,
                "os_version": det_version,
                "crypto_signals": crypto_matches,
            },
            "readiness_score": score,
            "status": status,
            "missing_fields": missing_fields,
            "support_matrix": matrix_result,
            "recommended_commands": recommended_commands,
            "next_steps": next_steps,
        }
