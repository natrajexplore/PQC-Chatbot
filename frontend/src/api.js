const API_BASE = import.meta.env.VITE_API_BASE_URL || "/api";

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });

  if (!res.ok) {
    let detail = res.statusText;
    try {
      const err = await res.json();
      detail = err.detail ? JSON.stringify(err.detail) : JSON.stringify(err);
    } catch {
      // keep statusText
    }
    throw new Error(`HTTP ${res.status}: ${detail}`);
  }
  return res.json();
}

export function fetchHealth() {
  return request("/health");
}

export function fetchMeta() {
  return request("/meta");
}

export function sendChat(payload) {
  return request("/chat", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function runAudit(payload) {
  return request("/audit", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function runReadiness(payload) {
  return request("/readiness", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
