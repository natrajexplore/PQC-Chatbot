import { useEffect, useRef, useState } from "react";
import {
  AlertTriangle,
  BookOpen,
  Bot,
  Check,
  ChevronDown,
  ChevronUp,
  Copy,
  Cpu,
  FileSearch,
  Loader2,
  MessageSquare,
  Send,
  ShieldCheck,
  Sparkles,
  Trash2,
  User,
} from "lucide-react";
import { fetchHealth, fetchMeta, sendChat } from "./api.js";
import InspectorView from "./components/InspectorView.jsx";
import MarkdownRenderer from "./components/MarkdownRenderer.jsx";

const DEFAULT_VENDORS = [
  { vendor: "cisco", product: "ios-xe", label: "Cisco IOS-XE (P1)" },
  { vendor: "cisco", product: "ise", label: "Cisco ISE (P1)" },
  { vendor: "juniper", product: "junos", label: "Juniper Junos" },
  { vendor: "paloalto", product: "pan-os", label: "Palo Alto PAN-OS" },
  { vendor: "fortinet", product: "fortios", label: "Fortinet FortiOS" },
  { vendor: "arista", product: "eos", label: "Arista EOS" },
  { vendor: "all", product: "all", label: "All Vendors (General)" },
];

const SUGGESTIONS_BY_VENDOR = {
  "cisco:ios-xe": {
    scratch: [
      "What is Harvest Now, Decrypt Later (HNDL) for IOS-XE VPNs?",
      "Does a quantum computer break AES-256 or RSA on IPsec?",
      "What is RFC 8784 PPK in plain English?",
      "What does FIPS 203 (ML-KEM) replace in IKEv2?",
    ],
    intermediate: [
      "Compare RFC 8784 PPK vs RFC 9370 on Cisco IOS-XE",
      "How do I migrate IOS-XE IKEv2 proposals to AES-256 and SHA-384?",
      "CNSA 2.0 transition timelines for Cisco IOS-XE routers",
      "What legacy DH groups and ciphers should I remove from IOS-XE?",
    ],
    advanced: [
      "Does Cisco IOS-XE 17.12 support RFC 8784 PPK?",
      "Does Cisco IOS-XE 17.12 support ML-DSA?",
      "Cisco IOS-XE IKEv2 PPK hardening and key rotation syntax",
      "Fragmentation and MTU sizing for PQ key exchanges on IOS-XE",
    ],
  },
  "cisco:ise": {
    scratch: [
      "Why does Cisco ISE care about Harvest Now, Decrypt Later?",
      "What is RadSec and how does it improve quantum readiness?",
      "Does a quantum computer break TLS 1.3 or RSA certificates?",
      "What is CBOM for Cisco ISE PKI inventory?",
    ],
    intermediate: [
      "Cisco ISE 3.3 TLS 1.3 and modern cipher readiness",
      "How does EAP-TLS framed-MTU impact post-quantum certificates?",
      "CNSA 2.0 deadlines for identity and NAC platforms like ISE",
      "General PQC migration checklist for PKI, certificates, and ISE",
    ],
    advanced: [
      "Does Cisco ISE 3.3 support TLS 1.3 & Modern Ciphers?",
      "Does Cisco ISE 3.2 support RadSec?",
      "Audit legacy TLS 1.0, UDP RADIUS MD5, and small framed-MTU on ISE",
      "Preparing Cisco ISE CA chains for larger ML-DSA signatures",
    ],
  },
  "juniper:junos": {
    scratch: [
      "What is Q-Day and why does it matter for Juniper Junos VPNs?",
      "Does a quantum computer break AES-256 or ECDH on SRX?",
      "What is hybrid mode key exchange in plain English?",
      "What is PPK (Post-Quantum Preshared Key)?",
    ],
    intermediate: [
      "Juniper Junos SRX IKEv2 group20 PQC readiness steps",
      "Compare RFC 8784 PPK vs RFC 9370 for Junos IPsec tunnels",
      "CNSA 2.0 timelines for Juniper routing and SRX firewalls",
      "What weak IKEv1 and DH groups must be deprecated on Junos?",
    ],
    advanced: [
      "Does Juniper Junos support RFC 8784 PPK on SRX?",
      "Juniper Junos IKEv2 proposal hardening with AES-256-GCM and SHA-384",
      "MTU and fragmentation planning for ML-KEM on Junos SRX",
      "Auditing legacy crypto policies on Juniper Junos",
    ],
  },
  "paloalto:pan-os": {
    scratch: [
      "Why is HNDL a risk for Palo Alto PAN-OS VPN tunnels?",
      "Does quantum computing break AES-256 or RSA on PAN-OS?",
      "What is ML-KEM (FIPS 203) in plain English?",
      "What is a Cryptographic Bill of Materials (CBOM)?",
    ],
    intermediate: [
      "Palo Alto PAN-OS PQC overview and crypto-agility steps",
      "Compare RFC 8784 PPK vs RFC 9370 for PAN-OS GlobalProtect/IPsec",
      "NIST IR 8547 and CNSA 2.0 milestones for NGFW firewalls",
      "Migration checklist for TLS inspection and PKI on PAN-OS",
    ],
    advanced: [
      "Does Palo Alto PAN-OS support RFC 8784 PPK?",
      "PAN-OS IKEv2 and TLS 1.3 cipher hardening baseline",
      "Handling larger ML-KEM and ML-DSA handshake sizes in PAN-OS",
      "Auditing deprecated IPsec/TLS ciphers on Palo Alto PAN-OS",
    ],
  },
  "fortinet:fortios": {
    scratch: [
      "What is Harvest Now, Decrypt Later for Fortinet FortiOS VPNs?",
      "Does a quantum computer break AES-256 or RSA on FortiGate?",
      "What is ML-DSA (FIPS 204) in plain English?",
      "What is hybrid key exchange for SSL/IPsec VPNs?",
    ],
    intermediate: [
      "Fortinet FortiOS PQC overview and IKEv2 transition plan",
      "Compare RFC 8784 PPK vs RFC 9370 on FortiOS IPsec",
      "CNSA 2.0 and NIST 2030/2035 deadlines for FortiOS",
      "Removing legacy SHA-1, 3DES, and DH group 14 on FortiOS",
    ],
    advanced: [
      "Does Fortinet FortiOS support RFC 8784 PPK?",
      "FortiOS IKEv2 AES-256-GCM, SHA-384, and DH group 20 hardening",
      "MTU and fragmentation impact of ML-KEM on FortiGate IPsec",
      "Auditing FortiOS TLS and VPN crypto configurations",
    ],
  },
  "arista:eos": {
    scratch: [
      "What is Q-Day and how does it affect Arista EOS networks?",
      "Does quantum computing break MACsec AES-256 or RSA?",
      "What is crypto-agility in plain English?",
      "What is SLH-DSA (FIPS 205) used for?",
    ],
    intermediate: [
      "Arista EOS PQC overview and readiness priorities",
      "SSH and TLS 1.3 hardening checklist for Arista EOS switches",
      "CNSA 2.0 transition timelines for data-center switching",
      "Code and firmware signing readiness (LMS/XMSS, SLH-DSA)",
    ],
    advanced: [
      "Does Arista EOS support MACsec AES-256 and TLS 1.3?",
      "Hardening SSH key exchange and ciphers on Arista EOS",
      "Validating PKI certificate automation ahead of ML-DSA on EOS",
      "Auditing legacy crypto and SNMP/TLS settings on Arista EOS",
    ],
  },
  "all:all": {
    scratch: [
      "Does a quantum computer break AES-256 or RSA?",
      "What is Harvest Now, Decrypt Later (HNDL)?",
      "What is CBOM?",
      "What does FIPS 203 (ML-KEM) replace?",
    ],
    intermediate: [
      "NIST PQC deadlines 2030 2035 and CNSA 2.0 timeline",
      "General PQC migration checklist for TLS, SSH, PKI, and code signing",
      "How does hybrid key exchange work?",
      "Compare RFC 8784 PPK vs RFC 9370",
    ],
    advanced: [
      "Packet size and MTU considerations for ML-KEM-1024",
      "Explain RFC 8784 PPK mixing into SKEYSEED",
      "Compare ML-DSA (FIPS 204), SLH-DSA (FIPS 205), and FN-DSA (Draft FIPS 206)",
      "Phased enterprise PQC migration runbook and rollback checks",
    ],
  },
};

function getSuggestions(vendor, product, level) {
  const key = `${vendor}:${product}`;
  const bucket = SUGGESTIONS_BY_VENDOR[key] || SUGGESTIONS_BY_VENDOR["all:all"];
  return bucket[level] || bucket.scratch;
}

function AssistantMessage({ msg }) {
  const [citationsOpen, setCitationsOpen] = useState(false);
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(msg.content || "");
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      // ignore
    }
  };

  const matrixStatus = msg.support_matrix?.status;

  return (
    <div className="msg-row assistant">
      <div className="avatar assistant-avatar">
        <Bot size={18} />
      </div>
      <div className="msg-card">
        <div className="msg-meta-bar">
          <div className="badge-group">
            {msg.mode && (
              <span className={`mode-pill ${msg.mode}`}>
                <Cpu size={12} />
                {msg.mode === "jev"
                  ? `TypeSafe Jev · ${msg.routing?.model || "jev-latest"}`
                  : "OpenAI-Compatible LLM"}
              </span>
            )}
            {msg.routing?.intent && (
              <span className="intent-pill">intent: {msg.routing.intent}</span>
            )}
            {matrixStatus && (
              <span className={`status-badge ${matrixStatus}`}>
                {matrixStatus.toUpperCase()}
              </span>
            )}
          </div>
          <button type="button" className="icon-btn" onClick={handleCopy} title="Copy answer">
            {copied ? <Check size={13} /> : <Copy size={13} />}
          </button>
        </div>

        {msg.guardrail_warnings?.length > 0 && (
          <div className="alert warning compact">
            <AlertTriangle size={15} />
            <div>
              {msg.guardrail_warnings.map((w, i) => (
                <div key={i}>{w}</div>
              ))}
            </div>
          </div>
        )}

        <MarkdownRenderer content={msg.content} />

        <div className="msg-footer">
          {msg.tool_trace?.length > 0 && (
            <div className="trace-pills">
              {msg.tool_trace.map((tool) => (
                <span key={tool} className="trace-pill">
                  {tool}
                </span>
              ))}
            </div>
          )}

          {msg.citations?.length > 0 && (
            <button
              type="button"
              className="citations-toggle"
              onClick={() => setCitationsOpen((o) => !o)}
            >
              <BookOpen size={13} />
              <span>{msg.citations.length} source(s)</span>
              {citationsOpen ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
            </button>
          )}
        </div>

        {citationsOpen && msg.citations?.length > 0 && (
          <div className="citations-drawer">
            {msg.citations.map((cit, idx) => (
              <div key={`${cit.source_id}-${idx}`} className="citation-item">
                <div className="citation-title">
                  {cit.title || cit.source_id}
                  <code className="inline-code">{cit.source_id}</code>
                </div>
                <div className="citation-meta">
                  {cit.standard && <span>{cit.standard}</span>}
                  <span>
                    {cit.vendor} / {cit.product} ({cit.os_version})
                  </span>
                  {cit.section && <span>§ {cit.section}</span>}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default function App() {
  const [activeTab, setActiveTab] = useState("chat");
  const [level, setLevel] = useState("scratch");
  const [selectedVendorKey, setSelectedVendorKey] = useState("all:all");
  const [osVersion, setOsVersion] = useState("");
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [health, setHealth] = useState("checking");
  const [meta, setMeta] = useState(null);
  const [vendorOptions, setVendorOptions] = useState(DEFAULT_VENDORS);
  const endRef = useRef(null);

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const [h, m] = await Promise.all([fetchHealth(), fetchMeta()]);
        if (!active) return;
        setHealth(h?.status === "ok" ? "online" : "offline");
        setMeta(m);
        if (Array.isArray(m?.products) && m.products.length > 0) {
          const dynamic = m.products.map((p) => {
            const v = p.vendor || "all";
            const prod = p.product || "all";
            const label =
              p.label ||
              `${v.charAt(0).toUpperCase() + v.slice(1)} ${prod.toUpperCase()}`;
            return { vendor: v, product: prod, label };
          });
          const hasAll = dynamic.some((d) => d.vendor === "all" && d.product === "all");
          setVendorOptions(
            hasAll
              ? dynamic
              : [...dynamic, { vendor: "all", product: "all", label: "All Vendors (General)" }]
          );
        }
      } catch {
        if (!active) return;
        setHealth("offline");
      }
    }
    load();
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending]);

  const [vendor, product] = selectedVendorKey.split(":");
  const selectedVendorOption =
    vendorOptions.find((opt) => `${opt.vendor}:${opt.product}` === selectedVendorKey) ||
    vendorOptions[0];
  const suggestions = getSuggestions(vendor, product, level);

  const submitMessage = async (text) => {
    const trimmed = text.trim();
    if (!trimmed || sending) return;

    const userMsg = { role: "user", content: trimmed };
    const nextHistory = messages.map((m) => ({ role: m.role, content: m.content }));
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setSending(true);

    try {
      const resp = await sendChat({
        message: trimmed,
        level,
        vendor: vendor || "all",
        product: product || "all",
        os_version: osVersion.trim() || null,
        history: nextHistory,
      });

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: resp.answer || "",
          mode: resp.mode,
          routing: resp.routing,
          tool_trace: resp.tool_trace || [],
          citations: resp.citations || [],
          support_matrix: resp.support_matrix,
          guardrail_warnings: resp.guardrail_warnings || [],
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: `Could not reach the FastAPI backend: ${err.message}`,
          guardrail_warnings: ["Ensure the backend server is running on http://127.0.0.1:8000."],
          tool_trace: [],
          citations: [],
        },
      ]);
    } finally {
      setSending(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      submitMessage(input);
    }
  };

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <ShieldCheck size={22} />
          </div>
          <div>
            <h1>PQC Chatbot</h1>
            <span className="brand-sub">Quantum-Safe Security Assistant</span>
          </div>
        </div>

        <div className="status-card">
          <div className="status-line">
            <span className={`status-dot ${health}`} />
            <span className="status-label">
              Backend: <strong>{health}</strong>
            </span>
          </div>
          {meta && (
            <div className="status-detail">
              Mode: <code>{meta.mode}</code>{" "}
              {meta.mode === "jev" && meta.jev?.model && (
                <span>({meta.jev.model})</span>
              )}
            </div>
          )}
        </div>

        <nav className="nav-list">
          <button
            type="button"
            className={`nav-item ${activeTab === "chat" ? "active" : ""}`}
            onClick={() => setActiveTab("chat")}
          >
            <MessageSquare size={17} />
            <span>PQC Tutor Chat</span>
          </button>
          <button
            type="button"
            className={`nav-item ${activeTab === "inspect" ? "active" : ""}`}
            onClick={() => setActiveTab("inspect")}
          >
            <FileSearch size={17} />
            <span>Config &amp; Readiness</span>
          </button>
        </nav>

        <div className="sidebar-divider" />

        <div className="sidebar-section">
          <label className="field-label">Learning Level</label>
          <div className="level-pills">
            {["scratch", "intermediate", "advanced"].map((lvl) => (
              <button
                key={lvl}
                type="button"
                className={level === lvl ? "active" : ""}
                onClick={() => setLevel(lvl)}
              >
                {lvl.charAt(0).toUpperCase() + lvl.slice(1)}
              </button>
            ))}
          </div>
        </div>

        <div className="sidebar-section">
          <label className="field-label" htmlFor="vendor-select">
            Vendor / Product Scope
          </label>
          <select
            id="vendor-select"
            className="sidebar-select"
            value={selectedVendorKey}
            onChange={(e) => setSelectedVendorKey(e.target.value)}
          >
            {vendorOptions.map((opt) => (
              <option key={`${opt.vendor}:${opt.product}`} value={`${opt.vendor}:${opt.product}`}>
                {opt.label}
              </option>
            ))}
          </select>
        </div>

        <div className="sidebar-section">
          <label className="field-label" htmlFor="os-version">
            OS Version (optional)
          </label>
          <input
            id="os-version"
            className="sidebar-input"
            type="text"
            value={osVersion}
            onChange={(e) => setOsVersion(e.target.value)}
            placeholder="e.g., 17.12 or 3.3"
          />
        </div>

        <div className="sidebar-footer">
          <p>Hybrid RAG · MCP Verification · Cited Answers</p>
        </div>
      </aside>

      <main className="main-area">
        {activeTab === "chat" ? (
          <div className="chat-layout">
            <header className="topbar">
              <div className="topbar-left">
                <h2>PQC Tutor Chat</h2>
                <span className="pill">{level}</span>
                {vendor !== "all" && (
                  <span className="pill accent">
                    {vendor} {product} {osVersion ? osVersion : ""}
                  </span>
                )}
              </div>
              {messages.length > 0 && (
                <button
                  type="button"
                  className="ghost-btn"
                  onClick={() => setMessages([])}
                >
                  <Trash2 size={14} />
                  Clear Chat
                </button>
              )}
            </header>

            <div className="messages-scroll">
              {messages.length === 0 ? (
                <div className="welcome-view">
                  <div className="welcome-badge">
                    <Sparkles size={15} />
                    <span>Grounded Post-Quantum Cryptography Assistant</span>
                  </div>
                  <h3>Ask anything about PQC, standards, or device hardening</h3>
                  <p className="muted">
                    Every answer is backed by verified hybrid RAG documentation, mandatory MCP checks,
                    and explicit source citations—zero hallucinated CLI syntax.
                  </p>
                  <p className="small muted" style={{ marginTop: 18, marginBottom: -16 }}>
                    Suggested for <strong>{selectedVendorOption?.label || "All Vendors"}</strong> ·{" "}
                    <strong>{level}</strong>
                  </p>
                  <div className="suggestion-grid">
                    {suggestions.map((s) => (
                      <button
                        key={`${selectedVendorKey}-${level}-${s}`}
                        type="button"
                        className="suggestion-card"
                        onClick={() => submitMessage(s)}
                      >
                        <span>{s}</span>
                      </button>
                    ))}
                  </div>
                </div>
              ) : (
                <div className="messages-list">
                  {messages.map((msg, idx) =>
                    msg.role === "user" ? (
                      <div key={idx} className="msg-row user">
                        <div className="user-bubble">{msg.content}</div>
                        <div className="avatar user-avatar">
                          <User size={16} />
                        </div>
                      </div>
                    ) : (
                      <AssistantMessage key={idx} msg={msg} />
                    )
                  )}
                  {sending && (
                    <div className="msg-row assistant">
                      <div className="avatar assistant-avatar">
                        <Bot size={18} />
                      </div>
                      <div className="msg-card typing-card">
                        <Loader2 size={16} className="spin" />
                        <span>Routing via Jev &amp; verifying with MCP tools...</span>
                      </div>
                    </div>
                  )}
                  <div ref={endRef} />
                </div>
              )}
            </div>

            <footer className="composer-wrap">
              <div className="composer">
                <textarea
                  rows={1}
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder="Ask about Q-Day, CBOM, FIPS 203/204/205, Cisco IOS-XE IKEv2 PPK, or ISE..."
                  disabled={sending}
                />
                <button
                  type="button"
                  className="send-btn"
                  onClick={() => submitMessage(input)}
                  disabled={sending || !input.trim()}
                  aria-label="Send message"
                >
                  {sending ? <Loader2 size={18} className="spin" /> : <Send size={18} />}
                </button>
              </div>
              <div className="composer-hint">
                Press <strong>Enter</strong> to send · <strong>Shift+Enter</strong> for newline
              </div>
            </footer>
          </div>
        ) : (
          <InspectorView vendor={vendor} product={product} />
        )}
      </main>
    </div>
  );
}
