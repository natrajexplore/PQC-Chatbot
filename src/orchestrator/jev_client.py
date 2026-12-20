"""TypeSafe AI Jev (System One) decision client for grounded routing."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

from src.config import Settings, get_settings


class TypeSafeJevError(RuntimeError):
    """Raised when the TypeSafe Jev System One API fails or is unreachable."""


_ROUTING_QUESTIONS: dict[str, dict[str, Any]] = {
    "intent": {
        "type": "choice",
        "instructions": "Classify the primary intent of the user's Post-Quantum Cryptography question.",
        "criteria": {
            "concept": "General PQC explanation, quantum threat, Shor/Grover, or myth-busting",
            "glossary": "Definition of a PQC term, acronym, or standard name",
            "timeline": "NIST FIPS, NSA CNSA 2.0, or CISA migration dates and deadlines",
            "checklist": "Enterprise migration checklist across TLS, SSH, PKI, code signing, or CBOM",
            "support_matrix": "Checking whether a vendor/product/OS version supports a PQC feature",
            "config_audit": "Configuring or auditing device CLI, IPsec, IKEv2, RadSec, or TLS settings",
            "readiness": "Interpreting show command output or assessing PQC readiness",
        },
    },
    "feature": {
        "type": "choice",
        "instructions": "Identify the primary PQC feature or protocol mentioned, or none.",
        "criteria": {
            "PPK": "RFC 8784 post-quantum preshared key (PPK) in IKEv2",
            "RFC 9370": "Multiple key exchanges in IKEv2 (RFC 9370)",
            "ML-KEM": "FIPS 203 ML-KEM / Kyber key encapsulation",
            "ML-DSA": "FIPS 204 ML-DSA / Dilithium digital signatures",
            "SLH-DSA": "FIPS 205 SLH-DSA / SPHINCS+ hash-based signatures",
            "RadSec": "RADIUS over TLS (RadSec) or EAP-TLS framed-MTU",
            "TLS 1.3": "TLS 1.3 or hybrid TLS key exchange",
            "MACsec": "MACsec link-layer encryption",
            "none": "No specific vendor feature mentioned",
        },
    },
    "needs_config_guidance": {
        "type": "noul",
        "instructions": "Is the user asking for device configuration, hardening, or audit guidance?",
    },
}


def _extract_choice_value(raw: Any) -> str | None:
    if isinstance(raw, str):
        return raw.strip() or None
    if isinstance(raw, dict):
        for key in ("choice", "value", "selected", "answer", "label"):
            val = raw.get(key)
            if isinstance(val, str) and val.strip():
                return val.strip()
        probs = raw.get("probabilities") or raw.get("scores")
        if isinstance(probs, dict) and probs:
            best = max(probs.items(), key=lambda kv: float(kv[1]) if isinstance(kv[1], (int, float)) else -1.0)
            return str(best[0])
    return None


def _extract_bool_value(raw: Any) -> bool | None:
    if isinstance(raw, bool):
        return raw
    if isinstance(raw, (int, float)):
        return float(raw) >= 0.5
    if isinstance(raw, dict):
        for key in ("value", "answer", "result"):
            if isinstance(raw.get(key), bool):
                return bool(raw[key])
        for key in ("probability", "p", "score"):
            val = raw.get(key)
            if isinstance(val, (int, float)):
                return float(val) >= 0.5
    return None


class TypeSafeJevClient:
    """Calls TypeSafe AI's POST /v1/systemone endpoint using Python stdlib only."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.base_url = self.settings.typesafe_base_url.rstrip("/")
        self.model = self.settings.typesafe_model
        self.api_key = self.settings.typesafe_api_key
        self.timeout_seconds = self.settings.llm_timeout_seconds

    def classify_query(
        self,
        message: str,
        *,
        vendor: str | None = None,
        product: str | None = None,
        os_version: str | None = None,
    ) -> dict[str, Any]:
        """Classify user intent and PQC feature hint using TypeSafe Jev."""
        if not self.api_key:
            raise TypeSafeJevError("TYPESAFE_API_KEY is not configured.")

        state_parts = [f"User query: {message.strip()}"]
        if vendor or product or os_version:
            state_parts.append(
                f"Scope: vendor={vendor or 'all'}, product={product or 'general'}, os_version={os_version or 'unspecified'}"
            )
        payload: dict[str, Any] = {
            "model": self.model,
            "state": "\n".join(state_parts),
            "questions": _ROUTING_QUESTIONS,
        }

        url = f"{self.base_url}/v1/systemone"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_seconds) as resp:
                raw_body = resp.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:300]
            raise TypeSafeJevError(
                f"TypeSafe Jev endpoint '{url}' returned HTTP {exc.code}: {detail}"
            ) from exc
        except Exception as exc:
            raise TypeSafeJevError(
                f"TypeSafe Jev endpoint '{url}' (model '{self.model}') is unreachable: {exc}"
            ) from exc

        try:
            data = json.loads(raw_body)
        except json.JSONDecodeError as exc:
            raise TypeSafeJevError(f"TypeSafe Jev returned non-JSON response: {exc}") from exc

        answers = data.get("answers") or data.get("results") or data.get("questions") or data
        if not isinstance(answers, dict):
            answers = {}

        feature = _extract_choice_value(answers.get("feature"))
        if feature and feature.lower() == "none":
            feature = None

        return {
            "intent": _extract_choice_value(answers.get("intent")) or "concept",
            "feature_hint": feature,
            "needs_config_guidance": bool(_extract_bool_value(answers.get("needs_config_guidance"))),
            "model": self.model,
            "raw_keys": sorted(answers.keys()),
        }
