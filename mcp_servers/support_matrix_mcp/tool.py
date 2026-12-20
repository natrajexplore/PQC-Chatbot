"""Deterministic OS release to PQC capability support-matrix lookup."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from src.config import Settings, get_settings
from src.yaml_utils import load_yaml_file


def _parse_version_tuple(version: str | None) -> tuple[int, ...] | None:
    if not version:
        return None
    nums = [int(part) for part in re.findall(r"\d+", version)]
    return tuple(nums) if nums else None


def _version_matches_or_newer(version: str, min_version: str | None) -> bool:
    v_tuple = _parse_version_tuple(version)
    m_tuple = _parse_version_tuple(min_version)
    if v_tuple is None or m_tuple is None:
        return False
    max_len = max(len(v_tuple), len(m_tuple))
    padded_v = v_tuple + (0,) * (max_len - len(v_tuple))
    padded_m = m_tuple + (0,) * (max_len - len(m_tuple))
    return padded_v >= padded_m


class SupportMatrixTool:
    """Loads YAML support matrices across all vendor packs."""

    def __init__(self, settings: Settings | None = None, vendor_packs_dir: Path | None = None) -> None:
        self.settings = settings or get_settings()
        self.vendor_packs_dir = vendor_packs_dir or self.settings.vendor_packs_dir
        self._matrices: dict[tuple[str, str], dict[str, Any]] = {}
        self.reload()

    def reload(self) -> None:
        self._matrices.clear()
        if not self.vendor_packs_dir.is_dir():
            return
        for path in sorted(self.vendor_packs_dir.rglob("support_matrix.yaml")):
            data = load_yaml_file(path)
            if not isinstance(data, dict):
                continue
            vendor = str(data.get("vendor", "")).lower()
            product = str(data.get("product", "")).lower()
            if vendor and product:
                self._matrices[(vendor, product)] = data

    def list_products(self) -> list[dict[str, str]]:
        return [
            {
                "vendor": vendor,
                "product": product,
                "last_verified": str(matrix.get("last_verified", "")),
                "source_url": str(matrix.get("source_url", "")),
            }
            for (vendor, product), matrix in sorted(self._matrices.items())
        ]

    def lookup(
        self,
        vendor: str,
        product: str,
        os_version: str | None = None,
        feature: str | None = None,
    ) -> dict[str, Any]:
        key = (vendor.strip().lower(), product.strip().lower())
        matrix = self._matrices.get(key)
        if matrix is None:
            return {
                "tool": "support-matrix-mcp",
                "vendor": vendor,
                "product": product,
                "os_version": os_version,
                "status": "unknown",
                "last_verified": None,
                "source_url": None,
                "entries": [],
                "message": (
                    f"No curated support matrix found for {vendor} {product}. "
                    "Verify manually against official vendor release notes."
                ),
            }

        raw_entries = list(matrix.get("entries") or [])
        if feature:
            needle = feature.strip().lower()
            raw_entries = [
                e
                for e in raw_entries
                if needle in str(e.get("feature", "")).lower()
                or needle in str(e.get("standard", "")).lower()
            ]

        evaluated_entries: list[dict[str, Any]] = []
        norm_version = os_version.strip() if os_version else None
        for entry in raw_entries:
            base_status = str(entry.get("status", "unknown")).lower()
            min_version = entry.get("min_version")
            supported_versions = [str(v) for v in (entry.get("supported_versions") or [])]

            resolved_status = base_status
            if norm_version:
                if base_status == "unsupported":
                    resolved_status = "unsupported"
                elif norm_version in supported_versions or any(
                    norm_version.startswith(f"{sv}.") for sv in supported_versions
                ):
                    resolved_status = base_status
                elif base_status == "partial" and min_version and _version_matches_or_newer(norm_version, str(min_version)):
                    # Only report 'partial' if exact version is in the major.minor train of min_version;
                    # otherwise treat unverified future releases (e.g., 99.1) as 'unknown'.
                    norm_mm = ".".join(norm_version.split(".")[:2])
                    min_mm = ".".join(str(min_version).split(".")[:2])
                    resolved_status = "partial" if norm_mm == min_mm else "unknown"
                elif min_version and _version_matches_or_newer(norm_version, str(min_version)):
                    resolved_status = "unknown"
                else:
                    if base_status == "supported" and min_version:
                        resolved_status = "unsupported"
                    else:
                        resolved_status = "unknown"

            evaluated_entries.append(
                {
                    "feature": entry.get("feature"),
                    "standard": entry.get("standard"),
                    "min_version": min_version,
                    "supported_versions": supported_versions,
                    "status": resolved_status,
                    "caveats": entry.get("caveats", ""),
                }
            )

        if not evaluated_entries:
            overall = "unknown"
        else:
            statuses = {e["status"] for e in evaluated_entries}
            if statuses == {"supported"}:
                overall = "supported"
            elif statuses == {"unsupported"}:
                overall = "unsupported"
            elif "unknown" in statuses and not (statuses & {"supported", "partial"}):
                overall = "unknown"
            elif "supported" in statuses or "partial" in statuses:
                overall = "partial"
            else:
                overall = "unknown"

        return {
            "tool": "support-matrix-mcp",
            "vendor": matrix.get("vendor"),
            "product": matrix.get("product"),
            "os_version": norm_version,
            "status": overall,
            "last_verified": matrix.get("last_verified"),
            "source_url": matrix.get("source_url"),
            "entries": evaluated_entries,
            "message": (
                "Verify unknown or partial releases manually against official vendor release notes."
                if overall in {"unknown", "partial"}
                else ""
            ),
        }
