"""Lightweight Streamlit web UI for the PQC Chatbot."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

from src.config import get_settings


def _api_request(base_url: str, path: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    url = f"{base_url.rstrip('/')}{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if payload is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=90) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    try:
        import streamlit as st  # type: ignore
    except ImportError as exc:
        raise RuntimeError("Install streamlit to run the web UI: pip install -e .") from exc

    settings = get_settings()
    st.set_page_config(page_title="PQC Network Security Chatbot", layout="wide")
    st.title("PQC Network Security Chatbot")
    st.caption("Cisco IOS-XE (P1) | Cisco ISE (P1) | Multi-Vendor | Hybrid RAG + Mandatory MCP Tools")

    with st.sidebar:
        st.header("Session Scope")
        api_base_url = st.text_input("Backend API URL", value=settings.api_base_url)
        level = st.selectbox("Learning Level", ["scratch", "intermediate", "advanced"], index=0)
        vendor_choice = st.selectbox(
            "Vendor / Product Focus",
            [
                ("cisco", "ios-xe", "Cisco IOS-XE (P1)"),
                ("cisco", "ise", "Cisco ISE (P1)"),
                ("juniper", "junos", "Juniper Junos"),
                ("paloalto", "pan-os", "Palo Alto PAN-OS"),
                ("fortinet", "fortios", "Fortinet FortiOS"),
                ("arista", "eos", "Arista EOS"),
                ("all", "all", "All Vendors"),
            ],
            format_func=lambda item: item[2],
        )
        vendor, product, _ = vendor_choice
        os_version = st.text_input("OS Version (optional)", placeholder="e.g., 17.12 or 3.3")

    chat_tab, inspect_tab = st.tabs(["PQC Tutor Chat", "Config & Readiness Inspector"])

    if "messages" not in st.session_state:
        st.session_state.messages = []

    with chat_tab:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                if msg.get("tool_trace"):
                    st.caption("MCP Tools: " + " | ".join(msg["tool_trace"]))
                if msg.get("citations"):
                    with st.expander("Sources & Citations"):
                        for cit in msg["citations"]:
                            st.markdown(
                                f"- **{cit.get('title')}** (`{cit.get('source_id')}`) "
                                f"— {cit.get('standard')} | {cit.get('vendor')} {cit.get('product')} {cit.get('os_version')}"
                            )

        prompt = st.chat_input("Ask about PQC concepts, Cisco IOS-XE IKEv2 PPK, Cisco ISE, or multi-vendor hardening...")
        if prompt:
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            with st.chat_message("assistant"):
                try:
                    history = [
                        {"role": m["role"], "content": m["content"]}
                        for m in st.session_state.messages[:-1]
                    ]
                    resp = _api_request(
                        api_base_url,
                        "/chat",
                        {
                            "message": prompt,
                            "level": level,
                            "vendor": vendor,
                            "product": product,
                            "os_version": os_version or None,
                            "history": history,
                        },
                    )
                    answer = resp.get("answer", "")
                    tool_trace = resp.get("tool_trace", [])
                    citations = resp.get("citations", [])
                    st.markdown(answer)
                    if tool_trace:
                        st.caption("MCP Tools: " + " | ".join(tool_trace))
                    if citations:
                        with st.expander("Sources & Citations"):
                            for cit in citations:
                                st.markdown(
                                    f"- **{cit.get('title')}** (`{cit.get('source_id')}`) "
                                    f"— {cit.get('standard')} | {cit.get('vendor')} {cit.get('product')} {cit.get('os_version')}"
                                )
                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": answer,
                            "tool_trace": tool_trace,
                            "citations": citations,
                        }
                    )
                except (urllib.error.URLError, TimeoutError, OSError) as exc:
                    st.error(f"Could not reach FastAPI backend at {api_base_url}: {exc}")

    with inspect_tab:
        st.subheader("Paste Crypto Config or Read-Only `show` Output")
        mode = st.radio("Inspection Mode", ["Crypto Config Audit (config-audit-mcp)", "Readiness Score (readiness-mcp)"])
        pasted = st.text_area("Input", height=220, placeholder="Paste Cisco IOS-XE / ISE config or `show version` output...")
        if st.button("Run Check"):
            try:
                if mode.startswith("Crypto Config"):
                    result = _api_request(
                        api_base_url,
                        "/audit",
                        {"config_text": pasted, "vendor": vendor, "product": product},
                    )
                    st.write(f"**Findings:** {result.get('finding_count', 0)} — {result.get('message', '')}")
                    for finding in result.get("findings", []):
                        st.markdown(
                            f"**[{finding['severity'].upper()}] {finding['rule_id']}** "
                            f"(line {finding['line_number']}): {finding['message']}\n\n"
                            f"`{finding['matched_line']}`\n\n"
                            f"*Remediation:* {finding['remediation']}"
                        )
                else:
                    result = _api_request(
                        api_base_url,
                        "/readiness",
                        {"cli_output": pasted, "vendor": vendor, "product": product},
                    )
                    st.metric("Readiness Score", f"{result.get('readiness_score', 0)} / 100")
                    st.write(f"**Status:** `{result.get('status')}`")
                    if result.get("missing_fields"):
                        st.warning(f"Missing fields: {', '.join(result['missing_fields'])}")
                    if result.get("recommended_commands"):
                        st.markdown("**Run these read-only commands:**")
                        st.code("\n".join(result["recommended_commands"]))
                    for step in result.get("next_steps", []):
                        st.markdown(f"- {step}")
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                st.error(f"Could not reach FastAPI backend at {api_base_url}: {exc}")


if __name__ == "__main__":
    main()
