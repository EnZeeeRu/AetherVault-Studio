/* custom_ui/_template_wmw/arvos_client.js — Zero-Dependency ArVOS Browser SDK (MIT License) */
(function (global) {
  "use strict";

  function _readBootToken() {
    const meta = document.querySelector('meta[name="avs-token"]');
    return meta ? String(meta.getAttribute("content") || "").trim() : "";
  }

  class ArVOSClient {
    constructor(baseUrl) {
      this.baseUrl = String(baseUrl || "").replace(/\/+$/, "");
      this.token = _readBootToken();
    }

    _headers(isJson) {
      const h = {};
      if (isJson) h["Content-Type"] = "application/json";
      if (this.token) h["X-AVS-Token"] = this.token;
      return h;
    }

    async get(path) {
      const r = await fetch(this.baseUrl + path, { headers: this._headers(false) });
      return r.json();
    }

    async post(path, body) {
      const r = await fetch(this.baseUrl + path, {
        method: "POST",
        headers: this._headers(true),
        body: JSON.stringify(body || {}),
      });
      return r.json();
    }

    capabilities() { return this.get("/api/capabilities/summary"); }
    status() { return this.get("/status"); }
    listShells() { return this.get("/api/ui/shells"); }
    listPresets() { return this.get("/api/presets"); }
    applyPreset(presetId) { return this.post("/api/presets/" + encodeURIComponent(presetId) + "/apply", {}); }
    resetPreset(presetId) { return this.post("/api/presets/" + encodeURIComponent(presetId || "everyday_companion") + "/reset", {}); }
    listPolicies() { return this.get("/api/policy/profiles"); }
    listFileHosts() { return this.get("/api/file_hosts/hosts"); }
    worldBriefing(opts) { return this.post("/api/world/briefing", opts || {}); }
    sendBugReport(payload) { return this.post("/api/errors/send_report", payload || {}); }

    async streamChat(sessionId, message, onEvent) {
      const resp = await fetch(this.baseUrl + "/chat_stream", {
        method: "POST",
        headers: this._headers(true),
        body: JSON.stringify({ session_id: sessionId || "session_main", message: String(message || "") }),
      });
      if (!resp.ok || !resp.body) {
        throw new Error("ArVOS /chat_stream HTTP " + resp.status);
      }
      const reader = resp.body.getReader();
      const decoder = new TextDecoder("utf-8");
      let buf = "";
      while (true) {
        const chunk = await reader.read();
        if (chunk.done) break;
        buf += decoder.decode(chunk.value, { stream: true });
        const lines = buf.split("\n");
        buf = lines.pop() || "";
        for (let i = 0; i < lines.length; i++) {
          const line = lines[i].trim();
          if (!line) continue;
          try {
            const ev = JSON.parse(line);
            if (typeof onEvent === "function") onEvent(ev);
          } catch (_) {}
        }
      }
    }
  }

  global.ArVOSClient = ArVOSClient;
})(typeof window !== "undefined" ? window : globalThis);
