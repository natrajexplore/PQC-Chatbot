import { useState } from "react";
import {
  Activity,
  AlertTriangle,
  Check,
  CheckCircle2,
  Copy,
  FileCode2,
  Loader2,
  ShieldAlert,
  Sparkles,
} from "lucide-react";
import { runAudit, runReadiness } from "../api.js";

const SAMPLE_CONFIG = `crypto isakmp policy 10
 encr 3des
 hash sha1
 authentication pre-share
 group 14
crypto ikev2 proposal LEGACY-PROP
 encryption aes-cbc-128
 integrity sha256
 group 14`;

const SAMPLE_SHOW = `Cisco IOS XE Software, Version 17.12.01
crypto ikev2 proposal PQC-READY
 encryption aes-gcm-256
 prf sha384
 group 20`;

export default function InspectorView({ vendor, product }) {
  const [mode, setMode] = useState("audit");
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [auditResult, setAuditResult] = useState(null);
  const [readinessResult, setReadinessResult] = useState(null);
  const [copiedCmds, setCopiedCmds] = useState(false);

  const handleLoadSample = () => {
    setError("");
    if (mode === "audit") {
      setInput(SAMPLE_CONFIG);
      setAuditResult(null);
    } else {
      setInput(SAMPLE_SHOW);
      setReadinessResult(null);
    }
  };

  const handleRun = async () => {
    if (!input.trim()) {
      setError("Paste a configuration snippet or show command output first.");
      return;
    }
    setError("");
    setLoading(true);
    try {
      if (mode === "audit") {
        const res = await runAudit({ config_text: input, vendor, product });
        setAuditResult(res);
      } else {
        const res = await runReadiness({ cli_output: input, vendor, product });
        setReadinessResult(res);
      }
    } catch (err) {
      setError(err.message || "Request failed.");
    } finally {
      setLoading(false);
    }
  };

  const handleCopyCommands = async (cmds) => {
    try {
      await navigator.clipboard.writeText(cmds.join("\n"));
      setCopiedCmds(true);
      setTimeout(() => setCopiedCmds(false), 1800);
    } catch {
      // ignore
    }
  };

  const score = readinessResult?.readiness_score ?? 0;
  const scoreColor = score >= 80 ? "var(--emerald)" : score >= 50 ? "var(--amber)" : "var(--rose)";

  return (
    <div className="inspector-wrap">
      <div className="inspector-header">
        <div>
          <h2>Config &amp; Readiness Inspector</h2>
          <p className="muted">
            Paste device configuration or read-only <code>show</code> output for deterministic MCP verification.
            Active scope: <span className="pill">{vendor}</span> <span className="pill">{product}</span>
          </p>
        </div>
        <div className="segmented">
          <button
            type="button"
            className={mode === "audit" ? "active" : ""}
            onClick={() => {
              setMode("audit");
              setError("");
            }}
          >
            <FileCode2 size={15} />
            Crypto Audit
          </button>
          <button
            type="button"
            className={mode === "readiness" ? "active" : ""}
            onClick={() => {
              setMode("readiness");
              setError("");
            }}
          >
            <Activity size={15} />
            Readiness Score
          </button>
        </div>
      </div>

      <div className="inspector-grid">
        <div className="card">
          <div className="card-header">
            <span>{mode === "audit" ? "Configuration Snippet" : "Read-Only CLI Output"}</span>
            <button type="button" className="ghost-btn" onClick={handleLoadSample}>
              <Sparkles size={14} />
              Load Sample
            </button>
          </div>
          <textarea
            className="inspector-textarea"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={
              mode === "audit"
                ? "Paste Cisco IOS-XE / ISE / firewall crypto config..."
                : "Paste `show version`, `show crypto ikev2 proposal`, or TLS output..."
            }
          />
          {error && <div className="alert error">{error}</div>}
          <div className="card-actions">
            <button type="button" className="primary-btn" onClick={handleRun} disabled={loading}>
              {loading ? <Loader2 size={16} className="spin" /> : null}
              {loading ? "Analyzing..." : mode === "audit" ? "Run Config Audit" : "Assess Readiness"}
            </button>
            <button
              type="button"
              className="ghost-btn"
              onClick={() => {
                setInput("");
                setError("");
                mode === "audit" ? setAuditResult(null) : setReadinessResult(null);
              }}
            >
              Clear
            </button>
          </div>
        </div>

        <div className="card results-card">
          <div className="card-header">
            <span>{mode === "audit" ? "Audit Findings (config-audit-mcp)" : "Readiness Summary (readiness-mcp)"}</span>
          </div>

          {mode === "audit" && !auditResult && (
            <div className="empty-state">
              <ShieldAlert size={30} />
              <p>Run an audit to check for legacy ciphers, weak DH groups, SHA-1, IKEv1, or small MTUs.</p>
            </div>
          )}

          {mode === "audit" && auditResult && (
            <div className="audit-results">
              <div className="summary-row">
                {auditResult.finding_count === 0 ? (
                  <span className="status-badge supported">
                    <CheckCircle2 size={14} /> 0 Findings — Clean
                  </span>
                ) : (
                  <span className="status-badge unsupported">
                    <AlertTriangle size={14} /> {auditResult.finding_count} Finding(s)
                  </span>
                )}
                <span className="muted small">{auditResult.message}</span>
              </div>

              {(auditResult.findings || []).map((f, idx) => (
                <div key={`${f.rule_id}-${idx}`} className={`finding-card sev-${f.severity}`}>
                  <div className="finding-top">
                    <span className={`sev-badge sev-${f.severity}`}>{f.severity?.toUpperCase()}</span>
                    <strong>{f.rule_id}</strong>
                    <span className="muted small">line {f.line_number}</span>
                  </div>
                  <p className="finding-msg">{f.message}</p>
                  <code className="matched-line">{f.matched_line}</code>
                  <p className="finding-rem">
                    <strong>Remediation:</strong> {f.remediation}
                  </p>
                </div>
              ))}
            </div>
          )}

          {mode === "readiness" && !readinessResult && (
            <div className="empty-state">
              <Activity size={30} />
              <p>Paste `show version` and crypto policy output to compute a 0–100 PQC readiness score.</p>
            </div>
          )}

          {mode === "readiness" && readinessResult && (
            <div className="readiness-results">
              <div className="score-row">
                <div className="score-value" style={{ color: scoreColor }}>
                  {score}
                  <span>/100</span>
                </div>
                <span className="pill">{readinessResult.status}</span>
              </div>
              <div className="progress-track">
                <div className="progress-fill" style={{ width: `${Math.min(100, Math.max(0, score))}%`, background: scoreColor }} />
              </div>

              {readinessResult.detected && Object.keys(readinessResult.detected).length > 0 && (
                <div className="detected-grid">
                  {Object.entries(readinessResult.detected).map(([k, v]) => (
                    <div key={k} className="kv-chip">
                      <span className="kv-key">{k}</span>
                      <span className="kv-val">{String(v ?? "—")}</span>
                    </div>
                  ))}
                </div>
              )}

              {readinessResult.missing_fields?.length > 0 && (
                <div className="alert warning">
                  <strong>Missing fields:</strong> {readinessResult.missing_fields.join(", ")}
                </div>
              )}

              {readinessResult.recommended_commands?.length > 0 && (
                <div className="code-block">
                  <div className="code-block-header">
                    <span>Recommended Read-Only Commands</span>
                    <button
                      type="button"
                      className="icon-btn"
                      onClick={() => handleCopyCommands(readinessResult.recommended_commands)}
                    >
                      {copiedCmds ? <Check size={14} /> : <Copy size={14} />}
                      <span>{copiedCmds ? "Copied" : "Copy"}</span>
                    </button>
                  </div>
                  <pre>
                    <code>{readinessResult.recommended_commands.join("\n")}</code>
                  </pre>
                </div>
              )}

              {readinessResult.next_steps?.length > 0 && (
                <ul className="md-list">
                  {readinessResult.next_steps.map((step, i) => (
                    <li key={i}>{step}</li>
                  ))}
                </ul>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
