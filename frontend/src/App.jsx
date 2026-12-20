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

const SUGGESTIONS_BY_LEVEL = {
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
    "Does Cisco IOS-XE 17.12 support RFC 8784 PPK?",
    "Does Cisco IOS-XE 17.12 support ML-DSA?",
    "Packet size and MTU considerations for ML-KEM-1024",
    "Cisco ISE 3.3 TLS 1.3 and RadSec framed-MTU readiness",
  ],
};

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
  const suggestions = SUGGESTIONS_BY_LEVEL[level] || SUGGESTIONS_BY_LEVEL.scratch;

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
                  <div className="suggestion-grid">
                    {suggestions.map((s) => (
                      <button
                        key={s}
                        type="button"
                        className="suggestion-card"
                        onClick={() => {
                          if (s.includes("IOS-XE")) {
                            setSelectedVendorKey("cisco:ios-xe");
                            setOsVersion("17.12");
                          } else if (s.includes("Cisco ISE")) {
                            setSelectedVendorKey("cisco:ise");
                            setOsVersion("3.3");
                          }
                          submitMessage(s);
                        }}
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
